import ctypes
import hashlib
import json
import os
import struct
import sys
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import hid
import protocol as p

ROOT = Path(__file__).resolve().parent
UF2_HASH = 'a8081c8ab961cafe17856b8084c41947f497c65f557e4d849717f5dc2a9fd170'


def boot_drives():
    win = ctypes.windll.kernel32
    for drive in os.listdrives():
        if win.GetDriveTypeW(drive) != 2:  # DRIVE_REMOVABLE
            continue
        label = ctypes.create_unicode_buffer(256)
        if not win.GetVolumeInformationW(drive, label, len(label), None, None, None, None, 0):
            continue
        if label.value != 'RPI-RP2':
            continue
        root = Path(drive)
        with (root / 'INFO_UF2.TXT').open('rb') as f:
            info = f.read(2048).splitlines()
        if b'Board-ID: RPI-RP2' in info and any(b'UF2 Bootloader' in line for line in info):
            yield root


def detect():
    paths = [d['path'] for d in hid.enumerate(p.VENDOR_ID, p.PRODUCT_ID)
             if d['usage_page'] == p.CONFIG_USAGE_PAGE and d['usage'] == p.CONFIG_USAGE]
    drives = list(boot_drives())
    if len(paths) + len(drives) > 1:
        raise RuntimeError('Подключите только одну плату RP2040.')
    if drives:
        return 'boot', drives[0]
    return ('hid', paths[0]) if paths else ('offline', None)


def flash():
    data = (ROOT / 'remapper.uf2').read_bytes()
    if hashlib.sha256(data).hexdigest() != UF2_HASH:
        raise RuntimeError('Неверная контрольная сумма remapper.uf2')
    mode, drive = detect()
    if mode != 'boot':
        raise RuntimeError('Диск RPI-RP2 с загрузчиком RP2040 не найден.')
    with (drive / 'remapper.uf2').open('xb') as f:
        if f.write(data) != len(data):
            raise IOError('Неполная запись UF2')


@contextmanager
def opened(path):
    device = hid.device()
    device.open_path(path)
    try:
        yield device
    finally:
        device.close()


def command(device, opcode):
    buf = p.add_crc(bytes([p.REPORT_ID_CONFIG, p.CONFIG_VERSION, opcode]) + bytes(26))
    if device.send_feature_report(buf) != len(buf):
        raise IOError('Неполная отправка команды HID')


def keyboard_present(device):
    # Read descriptor ranges, never actual keystrokes. Page 0x08 (LEDs)
    # exists even without an external keyboard; require both A and D on page 7.
    def query(op, offset=0):
        report = struct.pack('<BBBI22x', p.REPORT_ID_CONFIG, p.CONFIG_VERSION, op, offset)
        device.send_feature_report(p.add_crc(report))
        data = p.get_feature_report(device, p.REPORT_ID_CONFIG, p.CONFIG_SIZE + 1)
        p.check_crc(data, struct.unpack('<I', data[-4:])[0])
        return data

    count, = struct.unpack_from('<I', query(p.GET_CONFIG), 14)
    missing = {0x70004, 0x70007}
    for offset in range(0, min(count, 4096), 3):
        data = query(p.GET_THEIR_USAGES, offset)
        for start, length in struct.iter_unpack('<II', data[1:25]):
            missing = {k for k in missing if not start <= k < start + length}
        if not missing:
            return True
    return False


BACKUPS = (Path(os.environ['LOCALAPPDATA']) / 'SnapTap-RP2040' / 'backups'
           if getattr(sys, 'frozen', False) else ROOT / 'backups')


def program(device, config, folder=BACKUPS):
    original = p.read_config(device)
    folder.mkdir(parents=True, exist_ok=True)
    backup = folder / datetime.now().strftime('%Y%m%d-%H%M%S-%f.json')
    backup.write_text(json.dumps(original, indent=2), encoding='utf-8')
    command(device, p.SUSPEND)
    try:
        try:
            p.stage(device, config)
            if p.read_config(device) != config:
                raise IOError('Проверка настроек не прошла. Flash не записана.')
            command(device, p.PERSIST_CONFIG)
            response = p.get_feature_report(device, p.REPORT_ID_CONFIG, p.CONFIG_SIZE + 1)
            p.check_crc(response, struct.unpack('<I', response[-4:])[0])
            if response[1] != p.PERSIST_CONFIG_SUCCESS:
                raise IOError(f'Ошибка Flash: код {response[1]}')
        except Exception:
            # Restore RAM where possible; never issue a speculative second flash write.
            p.stage(device, original)
            raise
    finally:
        command(device, p.RESUME)
    if p.read_config(device) != config:
        raise IOError('Настройки после записи не совпадают. Проверьте плату.')
    return backup.name


if __name__ == '__main__':
    print(detect())
