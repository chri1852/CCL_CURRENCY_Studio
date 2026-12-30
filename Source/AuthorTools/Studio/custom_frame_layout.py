"""Numeric slot coordinates for custom regular collection frames."""
from pathlib import Path

from banknotes import frame_key, identity
from currency_data import DataError, load_lua, quote
from native_currencies import CATALOG

CANVAS_SIZE = 2048
VISIBLE_TOP = 98
NOTE_WIDTH, NOTE_HEIGHT = 440, 177
FACES = ('front', 'back')
LAYOUT_FILES = {'regular': 'layout.lua', 'collectible': 'collectible-layout.lua'}
DOUBLE_SIDED_FILE = 'collectible-double-sided.lua'
POSITION_KEYS = {'regular': 'positions', 'collectible': 'collectible_positions'}


def frame_notes(currency, collectible):
    return {frame_key(note): note for note in currency.get('notes', [])
            if bool(note.get('collectible')) == collectible and note.get('enabled', True)}


def editor_values(currency, collectible):
    notes = frame_notes(currency, collectible)
    if collectible:
        return sorted(notes, key=lambda key: identity(notes[key]))
    values = {int(value) for value in notes}
    if currency.get('native') and not collectible:
        values.update(CATALOG.get(currency.get('code'), {}).get('values', ()))
    return [str(value) for value in sorted(values)]


def vertical(notes, value, face):
    return notes.get(value, {}).get(face + '_settings', {}).get('isVertical', False) is True


def footprint(is_vertical):
    return (NOTE_HEIGHT, NOTE_WIDTH) if is_vertical else (NOTE_WIDTH, NOTE_HEIGHT)


def top_left(entry, is_vertical):
    x, y = (str(entry.get(axis, '')).strip() for axis in ('x', 'y'))
    if not x and not y:
        return None
    try:
        x, y = int(x), int(y)
    except ValueError as error:
        raise DataError('Enter whole numbers for both X and Y.') from error
    width, height = footprint(is_vertical)
    max_x, max_y = CANVAS_SIZE - width, CANVAS_SIZE - height
    if not (0 <= x <= max_x and VISIBLE_TOP <= y <= max_y):
        raise DataError(f'The slot must fit on the visible frame. Use X 0–{max_x} and Y {VISIBLE_TOP}–{max_y}.')
    return x, y


def stage(path, draft, settings, values, code, kind):
    collectible = kind == 'collectible'
    faces_to_stage = ('front',) if collectible and not settings.get('collectible_double_sided') else FACES
    notes = frame_notes(draft, collectible)
    positions = settings.get(POSITION_KEYS[kind], {})
    rows = []
    for denomination in values:
        value = str(denomination)
        faces = []
        for face in faces_to_stage:
            is_vertical = vertical(notes, value, face)
            try:
                location = top_left(positions.get(value, {}).get(face, {}), is_vertical)
            except DataError as error:
                raise DataError(f'{code} {kind} frame, {value} {face}: {error}') from error
            fields = ['vertical=true'] if is_vertical else []
            if location is not None:
                fields.extend((f'x={location[0]}', f'y={location[1]}'))
            if fields:
                faces.append(face + '={' + ','.join(fields) + '}')
        if faces:
            key = str(denomination) if isinstance(denomination, int) else quote(denomination)
            rows.append(f'[{key}]={{' + ','.join(faces) + '}')
    if rows:
        path.write_text('return {\n' + ',\n'.join(rows) + '\n}\n', encoding='utf-8')
    else:
        path.unlink(missing_ok=True)


def import_layouts(currency, package, directory):
    names = set(package.namelist())
    for kind, filename in LAYOUT_FILES.items():
        path = f'{directory}/{filename}'
        if path not in names:
            continue
        entries = load_lua(package.read(path).decode('utf-8'))
        notes = frame_notes(currency, kind == 'collectible')
        positions = currency['collection_frame'].setdefault(POSITION_KEYS[kind], {})
        for denomination, faces in entries.items():
            value = str(denomination)
            for face, entry in faces.items():
                if entry.get('vertical') and value in notes:
                    notes[value].setdefault(face + '_settings', {})['isVertical'] = True
                if 'x' in entry and 'y' in entry:
                    positions.setdefault(value, {})[face] = {axis: str(entry[axis]) for axis in ('x', 'y')}


class LayoutEditor:
    def __init__(self, parent, images, other_members):
        from tkinter import BooleanVar, ttk

        self.panel = ttk.Frame(parent)
        self.show_labels = BooleanVar(master=self.panel, value=True)
        ttk.Checkbutton(self.panel, text='Show currency and denomination',
                        variable=self.show_labels, command=self.update_label_visibility).pack(anchor='w')
        notebook = ttk.Notebook(self.panel)
        notebook.pack(fill='both', expand=True)
        self.editors = {}
        for kind, artwork in images.items():
            editor = SlotEditor(notebook, artwork, kind, other_members, self.show_labels)
            notebook.add(editor.panel, text=f'{kind.title()} frame positions')
            self.editors[kind] = editor

    def update_label_visibility(self):
        state = 'normal' if self.show_labels.get() else 'hidden'
        for editor in self.editors.values():
            editor.preview.itemconfigure('currency-denomination-label', state=state)

    def load(self, currency):
        for editor in self.editors.values():
            editor.load(currency)


class SlotEditor:
    def __init__(self, parent, artwork, kind, other_members, show_labels):
        from tkinter import Canvas, StringVar, ttk

        self.artwork = artwork
        self.other_members = other_members
        self.show_labels = show_labels
        self.kind = kind
        self.collectible = kind == 'collectible'
        self.faces = ('front',) if self.collectible else FACES
        self.position_key = POSITION_KEYS[kind]
        self.currency = {}
        self.loading = False
        self.value = StringVar(master=parent)
        self.denominations = {}
        self.coordinates = {face: {axis: StringVar(master=parent) for axis in ('x', 'y')} for face in FACES}
        self.status = {face: StringVar(master=parent) for face in FACES}
        self.background_path = None
        self.background = None

        panel = ttk.Frame(parent)
        self.panel = panel
        self.preview = Canvas(panel, width=352, height=352, bg='#253144', highlightthickness=0)
        self.preview.pack(side='left', anchor='n')
        controls = ttk.Frame(panel)
        controls.pack(side='left', anchor='n', padx=(12, 0))
        ttk.Label(controls, text='Pixels from the top-left of the\n2048 × 2048 artwork. Visible Y starts at 98.').pack(anchor='w', pady=(4, 8))
        ttk.Label(controls, text='Collectible banknote' if self.collectible else 'Currency and denomination').pack(anchor='w')
        self.denomination = ttk.Combobox(controls, textvariable=self.value, width=14, state='readonly')
        self.denomination.pack(anchor='w', pady=(0, 4))
        fields = ttk.Frame(controls)
        fields.pack(anchor='w', pady=(4, 0))
        ttk.Label(fields, text='Top-left X').grid(row=0, column=1, sticky='w', padx=(0, 8))
        ttk.Label(fields, text='Top-left Y').grid(row=0, column=2, sticky='w')
        self.entries = []
        for row, (face, coordinates) in enumerate(self.coordinates.items()):
            ttk.Label(fields, text=face.title()).grid(row=row * 2 + 1, column=0, sticky='w', padx=(0, 8))
            for column, variable in enumerate(coordinates.values(), 1):
                entry = ttk.Entry(fields, textvariable=variable, width=9)
                entry.grid(row=row * 2 + 1, column=column, sticky='w', padx=(0, 8))
                self.entries.append(entry)
                variable.trace_add('write', lambda *_, face=face: self.update_position(face))
            ttk.Label(fields, textvariable=self.status[face], wraplength=205).grid(
                row=row * 2 + 2, column=0, columnspan=3, sticky='w', pady=(2, 8))
        self.back_fields = [widget for row in (3, 4) for widget in fields.grid_slaves(row=row)]
        self.set_double_sided(False)
        self.value.trace_add('write', self.show_position)
        self.artwork.trace_add('write', self.draw)

    def set_double_sided(self, enabled):
        self.faces = FACES if enabled or not self.collectible else ('front',)
        for widget in self.back_fields:
            widget.grid() if 'back' in self.faces else widget.grid_remove()
        self.draw()

    def note_label(self, currency, value, notes):
        denomination = notes.get(value, {}).get("value", value)
        label = f"{currency.get('code', '')} {denomination}".strip()
        variant = notes.get(value, {}).get('collectible_label', '') if self.collectible else ''
        return f'{label} — {variant}' if variant else label

    def load(self, currency):
        selected = self.selected_value()
        self.currency = currency
        self.denominations = {}
        members = [currency, *self.other_members(currency)] if self.collectible else [currency]
        for member in members:
            notes = frame_notes(member, self.collectible)
            for value in editor_values(member, self.collectible):
                label = self.note_label(member, value, notes)
                if label in self.denominations:
                    base = label
                    index = 2
                    while label in self.denominations:
                        label = f'{base} ({index})'
                        index += 1
                self.denominations[label] = (member, value)
        self.denomination.configure(values=tuple(self.denominations), width=min(42, max(14, max(map(len, self.denominations), default=0))))
        label = next((label for label, (member, value) in self.denominations.items()
                      if (member.get('id'), value) == selected),
                     next(iter(self.denominations), ''))
        self.value.set(label)

    def selected_value(self):
        member, value = self.selected_note()
        return member.get('id'), value

    def selected_note(self):
        return self.denominations.get(self.value.get(), ({}, ''))

    def show_position(self, *_):
        self.loading = True
        member, value = self.selected_note()
        for entry in self.entries:
            entry.state(['!disabled'] if value and not member.get('frame_preview_only') else ['disabled'])
        faces = member.get('collection_frame', {}).get(self.position_key, {}).get(value, {})
        for face, coordinates in self.coordinates.items():
            entry = faces.get(face, {})
            for axis, variable in coordinates.items():
                variable.set(entry.get(axis, ''))
        self.loading = False
        self.draw()

    def update_position(self, face):
        member, value = self.selected_note()
        if self.loading or not value or member.get('frame_preview_only'):
            return
        settings = member.setdefault('collection_frame', {})
        faces = settings.setdefault(self.position_key, {}).setdefault(value, {})
        faces[face] = {axis: variable.get() for axis, variable in self.coordinates[face].items()}
        self.draw()

    def draw(self, *_):
        from PIL import Image, ImageTk

        path = self.artwork.get()
        if path != self.background_path:
            self.background_path, self.background = path, None
            if path and Path(path).is_file():
                try:
                    with Image.open(path) as image:
                        self.background = ImageTk.PhotoImage(image.resize((352, 352)), master=self.preview)
                except OSError:
                    pass
        self.preview.delete('all')
        if self.background:
            self.preview.create_image(0, 0, image=self.background, anchor='nw')
        elif not path:
            self.preview.create_text(176, 176, text=f'Choose {self.kind} frame artwork', fill='white')
        size = 352 / CANVAS_SIZE
        self.preview.create_rectangle(0, 0, 352, VISIBLE_TOP * size, fill='#172133',
                                      stipple='gray50', outline='')
        self.preview.create_line(0, VISIBLE_TOP * size, 352, VISIBLE_TOP * size,
                                 fill='#f7c35c', dash=(3, 3))
        selected_member, selected = self.selected_note()
        current = selected_member or self.currency
        for member in [self.currency, *self.other_members(self.currency)]:
            if member is current:
                continue
            notes = frame_notes(member, self.collectible)
            positions = member['collection_frame'].get(self.position_key, {})
            for value in editor_values(member, self.collectible):
                for face in self.faces:
                    is_vertical = vertical(notes, value, face)
                    try:
                        location = top_left(positions.get(value, {}).get(face, {}), is_vertical)
                    except DataError:
                        continue
                    if location is not None:
                        color = '#9aa5af'
                        self.draw_outline(location, footprint(is_vertical), size, color, 1, 'other-currency')
                        self.draw_denomination_label(member, value, location, is_vertical, size, color)

        notes = frame_notes(current, self.collectible)
        positions = current.get('collection_frame', {}).get(self.position_key, {})
        for status in self.status.values():
            status.set('')
        if not selected:
            self.status['front'].set(f'Add a {self.kind} banknote first.')
        colors = {'front': '#f7c35c', 'back': '#70d6df'}
        for value in sorted(editor_values(current, self.collectible), key=lambda value: value == selected):
            for face in self.faces:
                active = value == selected
                is_vertical = vertical(notes, value, face)
                try:
                    location = top_left(positions.get(value, {}).get(face, {}), is_vertical)
                except DataError as error:
                    if active:
                        self.status[face].set(str(error))
                    continue
                if location is None:
                    if active:
                        self.status[face].set('Automatic when both fields are blank.')
                    continue
                x, y = location
                width, height = footprint(is_vertical)
                color = colors[face] if active else '#9aa5af'
                self.draw_outline(location, (width, height), size, color, 2 if active else 1, 'current-currency')
                self.draw_denomination_label(current, value, location, is_vertical, size, color)
                if active:
                    if 'back' in self.faces:
                        self.preview.create_text(x * size + 4, y * size + 3, text=face[0].upper(),
                                                 fill=color, anchor='nw')
                    status = 'Open the currency to edit these coordinates.' if current.get('frame_preview_only') else f'{width} × {height} px'
                    self.status[face].set(status)

    def draw_denomination_label(self, currency, value, location, is_vertical, scale, color):
        x, y = location
        width, height = footprint(is_vertical)
        label = self.note_label(currency, value, frame_notes(currency, self.collectible))
        self.preview.create_text((x + width / 2) * scale, (y + height / 2) * scale,
                                 text=label, fill=color, font=('Segoe UI', 8),
                                 width=max(width, height) * scale - 6,
                                 angle=-90 if is_vertical else 0,
                                 state='normal' if self.show_labels.get() else 'hidden',
                                 tags=('currency-denomination-label',))

    def draw_outline(self, location, footprint, scale, color, stroke, tag):
        x, y = location
        width, height = footprint
        self.preview.create_rectangle(x * scale, y * scale, (x + width) * scale, (y + height) * scale,
                                      outline=color, width=stroke, tags=(tag,))
