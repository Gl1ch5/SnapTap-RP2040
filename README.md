<p align="center"><img src="assets/snap.png" width="84" alt="Snap Tap icon"></p>
<h1 align="center">Snap Tap for RP2040</h1>
<p align="center">Configure last-input priority on a USB keyboard adapter. Save once, then close the app.</p>
<p align="center"><a href="https://github.com/Gl1ch5/SnapTap-RP2040/releases/latest/download/SnapTap-RP2040.exe"><strong>Download for Windows x64</strong></a> · <a href="https://github.com/Gl1ch5/SnapTap-RP2040/releases/latest">Release notes &amp; checksum</a> · <a href="#ru">По-русски</a></p>

![Snap Tap desktop app with A and D enabled and F8 selected as the hardware toggle](assets/screenshot.png)

Snap Tap is a Windows configuration app for a **single RP2040 running [HID Remapper](https://github.com/jfedor2/hid-remapper)**. The keyboard plugs into the board, not directly into the PC. The board decides which key to send over USB. Windows does not need a background key filter.

## What the keyboard sends

| Physical input, in order | Output with Snap Tap on | Output with Snap Tap off |
|---|---|---|
| Hold A | A | A |
| Press D without releasing A | D | A + D |
| Release D, keep holding A | A | A |
| Release A | Nothing | Nothing |

**A + D** is the default pair. **W + S** is optional and has independent priority. The default **F8** binding switches between firmware layers 0 and 1, even after you close the app. A bound key is consumed by the board. Clear the binding if you need that key in Windows.

The main switch selects the **startup state**, not a live view of the current layer. A hardware toggle lasts until the next toggle or reset. Check the rules of the game or event before using SOCD.

## Connect the adapter

Use a USB data cable, a compatible RP2040 board and a USB keyboard socket. Disconnect power before wiring. Follow GPIO labels on your board, not the physical pin numbers of a different model.

```text
USB keyboard  →  USB host socket  →  RP2040  →  onboard USB  →  PC
```

| USB host socket | RP2040 | Raspberry Pi Pico pin |
|---|---|---:|
| D+ | GP0 | 1 |
| D− | GP1 | 2 |
| 5 V | VBUS (not 3V3) | 40 |
| Ground | GND | 38 |

See the [upstream single-Pico wiring guide](https://github.com/jfedor2/hid-remapper/blob/r2026-11-26/HARDWARE.md). Not every keyboard works with the single-Pico USB host.

## First run

1. Download **SnapTap-RP2040.exe** from [Releases](https://github.com/Gl1ch5/SnapTap-RP2040/releases/latest). The portable EXE includes Python and firmware. It requires Windows x64 and [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/). The interface is in Russian.
2. If the board already appears as **HID Remapper** with protocol 18, skip flashing. Otherwise hold **BOOTSEL** while connecting the board, then release it. Select **Установить прошивку** when `RPI-RP2` appears. This replaces the existing firmware.
3. Wait for **HID Remapper** and the keyboard status. Choose the pairs and startup state. Click the keyboard diagram or the hotkey field to assign a different toggle.
4. Click **Сохранить в память устройства** and confirm. Wait for the readback check before disconnecting. Close the app and test the sequence above in a keyboard tester.

> **Saving replaces the whole configuration**, including macros and custom mappings. The app backs up the previous configuration as JSON in `%LOCALAPPDATA%\SnapTap-RP2040\backups` (EXE) or `backups/` (source). To restore it, import the JSON in the [HID Remapper configuration tool](https://www.remapper.org/config/), review it and save to the device.

### Troubleshooting

| Symptom | Check |
|---|---|
| `Плата не подключена` | Try a data-capable USB cable and another port. BOOTSEL is only for flashing. |
| `Нет клавиатуры` | Windows sees the board, but it does not report both A and D as available inputs. Check D+/D−, VBUS, ground and the keyboard connection. |
| F8 reaches Windows | Confirm that the keyboard goes through the board and that the profile was saved. |
| Configuration read or write fails | Connect just one adapter. Close other configuration tools. Verify firmware compatibility. |

## Build from source

Windows x64, Python 3.13 and WebView2. Run in PowerShell from the repository root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe app.py
# Close the app before packaging.
.\build.cmd
```

`build.cmd` regenerates the multi-resolution icon, builds `dist\SnapTap-RP2040.exe` with PyInstaller and writes its `.sha256` file. To verify a release download:

```powershell
Get-FileHash .\SnapTap-RP2040.exe -Algorithm SHA256
```

Compare the result with the checksum attached to that release. The executable is not code-signed.

## How it works

- `profile_socd.py` generates the expression registers and sticky layer mapping.
- `device.py` detects BOOTSEL and HID, checks keyboard usage ranges, backs up the profile and verifies configuration transfers.
- `protocol/` adapts the upstream Python tools to `hidapi` feature reports. The interface uses VID:PID `CAFE:BAF2`, usage `FF00:0020` and report ID `100`.
- `app.py` connects the local HTML/CSS/JavaScript in `ui/` to Python through pywebview.

The bundled `remapper.uf2`, configuration protocol and SOCD logic are based on [HID Remapper r2026-11-26](https://github.com/jfedor2/hid-remapper/releases/tag/r2026-11-26) by Jacek Fedorynski. See [upstream license](protocol/LICENSE). Firmware SHA-256: `a8081c8ab961cafe17856b8084c41947f497c65f557e4d849717f5dc2a9fd170`. This independent project is not affiliated with Razer.

<a id="ru"></a>
## По-русски

[Скачать EXE для Windows x64](https://github.com/Gl1ch5/SnapTap-RP2040/releases/latest/download/SnapTap-RP2040.exe) · [Релизы и контрольная сумма](https://github.com/Gl1ch5/SnapTap-RP2040/releases/latest)

**Snap Tap** настраивает приоритет последней нажатой клавиши прямо на RP2040. Удерживайте A и нажмите D: компьютер получит только D. Отпустите D, не отпуская A, и снова сработает A.

1. При отключённом питании подключите USB-разъём клавиатуры к плате: D+ → GP0, D− → GP1, питание → VBUS, земля → GND. Саму плату подключите к ПК кабелем с передачей данных.
2. Если HID Remapper уже работает, пропустите прошивку. Для первой установки зажмите BOOTSEL при подключении и нажмите **«Установить прошивку»** после появления диска `RPI-RP2`.
3. Выберите A+D или добавьте W+S. Клик по схеме назначает горячую клавишу. По умолчанию **F8** переключает режим на плате и не передаётся в Windows.
4. Нажмите **«Сохранить в память устройства»**. Текущие настройки и макросы будут заменены. Копия старого профиля сохраняется в `%LOCALAPPDATA%\SnapTap-RP2040\backups`.
5. После подтверждения записи приложение можно закрыть. Главный переключатель задаёт состояние при подключении, а не показывает текущий слой.

Если видна плата, но выводится «Нет клавиатуры», проверьте именно вход клавиатуры на RP2040. Клавиатуру, подключённую напрямую к ПК, плата не обрабатывает.
