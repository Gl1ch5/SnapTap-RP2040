import ctypes
from threading import Lock

import webview
import device
import profile_socd
import protocol


class Api:
    def __init__(self):
        self._lock = Lock()
        self._path = None
        self._profile = None

    def status(self):
        with self._lock:
            try:
                state, path = device.detect()
                if state != 'hid':
                    self._path = None
                    return dict(state=state)
                with device.opened(path) as dev:
                    if path != self._path:
                        self._profile = profile_socd.recognize(protocol.read_config(dev))
                        self._path = path
                    keyboard = device.keyboard_present(dev)
                return dict(state='hid', profile=self._profile, keyboard=keyboard)
            except Exception as exc:
                self._path = None
                return dict(state='error', error=str(exc))

    def install(self):
        with self._lock:
            try:
                self._path = None
                device.flash()
                return dict(ok=True)
            except Exception as exc:
                return dict(error=str(exc))

    def save(self, profile):
        with self._lock:
            try:
                config = profile_socd.build(**profile)
                mode, path = device.detect()
                if mode != 'hid' or self._path != path:
                    raise RuntimeError('Подключение изменилось. Проверьте плату.')
                with device.opened(path) as dev:
                    backup = device.program(dev, config)
                self._profile = profile
                return dict(ok=True, backup=backup)
            except Exception as exc:
                self._path = None
                return dict(error=str(exc))

    def minimize(self):
        webview.windows[0].minimize()

    def close(self):
        if not self._lock.locked():
            webview.windows[0].destroy()


def create():
    ui = device.ROOT / 'ui'
    read = lambda name: (ui / name).read_text(encoding='utf-8')
    html = read('index.html').replace('/*STYLE*/', read('style.css')).replace('/*SCRIPT*/', read('panel.js'))
    api = Api()
    window = webview.create_window('Snap Tap • RP2040', html=html, js_api=api,
                                   width=1060, height=748, min_size=(800, 570),
                                   background_color='#0D0D0D', frameless=True,
                                   easy_drag=False, resizable=True)
    window.events.closing += lambda: not api._lock.locked()
    return window


if __name__ == '__main__':
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Gl1ch5.SnapTap.RP2040')
    create()
    webview.start(gui='edgechromium', icon=str(device.ROOT / 'assets' / 'snap.ico'))
