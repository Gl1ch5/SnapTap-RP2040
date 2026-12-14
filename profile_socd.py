"""Snap Tap profile generator for HID Remapper protocol 18."""
from string import ascii_uppercase

import protocol as p

CODES = {f'Key{k}': n for n, k in enumerate(ascii_uppercase, 4)}
CODES.update({f'Digit{k}': n for n, k in enumerate('1234567890', 30)})
CODES.update({f'F{k}': k+57 for k in range(1, 13)})
CODES.update(Enter=40, Escape=41, Backspace=42, Tab=43, Space=44, Minus=45,
             Equal=46, BracketLeft=47, BracketRight=48, Backslash=49,
             Semicolon=51, Quote=52, Backquote=53, Comma=54, Period=55,
             Slash=56, CapsLock=57, PrintScreen=70, ScrollLock=71, Pause=72,
             Insert=73, Home=74, PageUp=75, Delete=76, End=77, PageDown=78,
             ArrowRight=79, ArrowLeft=80, ArrowDown=81, ArrowUp=82,
             ContextMenu=101, ControlLeft=224, ShiftLeft=225, AltLeft=226,
             MetaLeft=227, ControlRight=228, ShiftRight=229, AltRight=230, MetaRight=231)


def usage(code):
    return f'0x{0x70000 + CODES[code]:08x}'


def priority(key, other, register):
    # Adapted from the project's “keyboard SOCD: last input priority” example.
    # Remember the winner while both are down; restore the remaining key on release.
    reg = register * 1000
    return (f'{reg} recall {key} prev_input_state_binary not bitwise_or '
            f'{other} input_state_binary not bitwise_or '
            f'{other} prev_input_state_binary not {other} input_state_binary mul not mul '
            f'{key} input_state_binary mul dup {reg} store')


def build(enabled=True, vertical=False, bind='F8'):
    if type(enabled) is not bool or type(vertical) is not bool or bind not in ('', *CODES):
        raise ValueError('Некорректный профиль')
    keys = ['KeyA', 'KeyD'] + (['KeyW', 'KeyS'] if vertical else [])
    if bind in keys:
        raise ValueError('Выберите клавишу вне пары SOCD')
    mappings, expressions = [], [''] * p.NEXPRESSIONS

    def add(source, target, layer, sticky=False):
        mappings.append(dict(source_usage=source, target_usage=target, layers=[layer],
                             sticky=sticky, tap=False, hold=False, scaling=1000,
                             source_port=0, target_port=0))

    if enabled or bind:
        for i, key in enumerate(keys):
            expressions[i] = priority(usage(key), usage(keys[i ^ 1]), i+1)
            add(f'0xfff3{i+1:04x}', usage(key), 0 if enabled else 1)
    if bind:
        # Sticky mappings implicitly release their own layer on the next press.
        add(usage(bind), '0xfff10001', 0, sticky=True)
    return dict(version=p.CONFIG_VERSION, unmapped_passthrough_layers=list(range(8)),
                partial_scroll_timeout=1000000, interval_override=0, tap_hold_threshold=200000,
                gpio_debounce_time_ms=5, our_descriptor_number=0, ignore_auth_dev_inputs=False,
                macro_entry_duration=1, gpio_output_mode=0, input_labels=0,
                normalize_gamepad_inputs=True, mappings=mappings, expressions=expressions,
                macros=[[] for _ in range(p.NMACROS)], quirks=[])


def recognize(config):
    maps = config['mappings']
    if not maps:
        return None
    bind = ''
    if maps[-1]['sticky']:
        bind = next((k for k in CODES if usage(k) == maps[-1]['source_usage']), '')
    values = dict(enabled=maps[0]['layers'] == [0], vertical=len(maps) >= 4, bind=bind)
    try:
        return values if build(**values) == config else None
    except ValueError:
        return None
