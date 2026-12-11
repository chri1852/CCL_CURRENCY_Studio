"""Optional background and border colors for a denomination's scanner icon."""
import re


def settings(row):
    from currency_data import DataError

    if 'scanner_colors' not in row:
        return {}
    colors = row['scanner_colors']
    if not isinstance(colors, dict) or colors.keys() - {'background', 'border'}:
        raise DataError('Invalid scanner icon colors')
    if any(not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color)
           for color in colors.values()):
        raise DataError('Scanner icon colors must be in #RRGGBB format')
    return {key: value.upper() for key,value in colors.items()}


def note_owner(note, notes):
    # Native scanner results aggregate by denomination tag, without rarity.
    return next((row for row in notes if row.get('value') == note.get('value')
                 and not row.get('collectible') and row.get('enabled', True)), note)


def note_colors(note, notes):
    owner = note_owner(note, notes)
    colors = owner.get('scanner_colors', {})
    return dict(colors) if isinstance(colors, dict) else {}


def store_note(note, notes, band, background):
    # Editing either rarity edits the shared denomination setting.
    for row in notes:
        if row.get('value') == note.get('value'):
            store(row, band, background)


def normalize_notes(notes):
    groups = {}
    for row in notes:
        colors = settings(row)  # Validate every selected draft, including rare rows.
        groups.setdefault(row.get('value'), []).append((row, colors))
    for group in groups.values():
        shared = {}
        for row, colors in sorted(group, key=lambda pair: bool(pair[0].get('collectible'))):
            for key, value in colors.items():
                shared.setdefault(key, value)
        for row, _ in group:
            if shared:
                row['scanner_colors'] = dict(shared)
            else:
                row.pop('scanner_colors', None)


def inherited_colors(note, notes):
    if not note.get('collectible'):
        return {}
    regular = next((row for row in notes if row.get('value') == note.get('value')
                    and not row.get('collectible') and row.get('enabled', True)), None)
    return regular.get('scanner_colors', {}) if regular is not None else {}


def copy(source, target):
    colors = settings(source)
    if colors:
        target['scanner_colors'] = colors
    else:
        target.pop('scanner_colors', None)


def background(row):
    from currency_data import DataError

    value = row.get('scanner_background', '')
    if not isinstance(value, str) or (value and not re.fullmatch(r'#[0-9a-fA-F]{6}', value)):
        raise DataError('Scanner background must be in #RRGGBB format')
    return value.upper()


def store(row, band, background):
    colors = {key: value for key, value in (('border', band), ('background', background)) if value}
    if colors:
        row['scanner_colors'] = colors
    else:
        row.pop('scanner_colors', None)


def migrate(currency):
    if 'scanner_background' in currency:
        shared = background(currency)
        if shared:
            for key in ('notes', 'denominations', 'coins'):
                for row in currency.get(key, []):
                    row.setdefault('scanner_colors', {}).setdefault('background', shared)
        currency.pop('scanner_background')
    for key in ('notes', 'denominations'):
        normalize_notes(currency.get(key, []))


def field(parent, variable, title):
    from tkinter import colorchooser, ttk

    frame = ttk.Frame(parent)
    ttk.Entry(frame, textvariable=variable, width=9).pack(side='left')

    def choose():
        initial = variable.get()
        _, color = colorchooser.askcolor(initial if re.fullmatch(r'#[0-9a-fA-F]{6}', initial) else None,
                                          parent=frame, title=title)
        if color:
            variable.set(color.upper())

    ttk.Button(frame, text='Choose…', command=choose).pack(side='left', padx=4)
    ttk.Button(frame, text='Clear', command=lambda: variable.set('')).pack(side='left')
    return frame
