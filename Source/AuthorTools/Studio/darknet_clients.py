"""Optional Darknet client profiles for generated story chains."""
import hashlib
import shutil
from pathlib import Path

from PIL import Image, ImageOps

from currency_data import DataError

PORTRAIT = 'DarknetClient/Portrait.png'


def settings(profile):
    name = profile.get('name') if isinstance(profile, dict) else None
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80 or not name.strip().isprintable():
        raise DataError('Enter a Darknet client name of 1–80 printable characters.')
    result = {'name': name.strip()}
    if 'portrait' in profile:
        if not isinstance(profile['portrait'], str) or not profile['portrait']:
            raise DataError('Invalid Darknet client portrait path')
        result['portrait'] = profile['portrait']
    elif 'portrait_asset' in profile:
        if profile['portrait_asset'] != PORTRAIT:
            raise DataError('Invalid packaged Darknet client portrait path')
        result['portrait_asset'] = PORTRAIT
    return result


def resolve_paths(project, directory):
    for choice in project.get('story_quests', {}).values():
        portrait = choice.get('client', {}).get('portrait')
        if portrait:
            choice['client']['portrait'] = str((directory / portrait).resolve())


def copy_project_images(project, directory, assets):
    for choice in project.get('story_quests', {}).values():
        client = choice.get('client', {})
        if client.get('portrait'):
            source = Path(client['portrait'])
            read_portrait(source)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()[:20]
            target = assets / f'{digest}.png'
            if source.resolve() != target.resolve():
                shutil.copy2(source,target)
            client['portrait'] = target.relative_to(directory).as_posix()


def read_portrait(path):
    try:
        with Image.open(path) as source:
            if source.format != 'PNG':
                raise ValueError('Expected PNG')
            return source.convert('RGBA')
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        raise DataError(f'Cannot read the Darknet client portrait PNG: {path}') from error


def stage(choice, directory):
    target = directory / PORTRAIT
    client = choice.get('client') if choice['enabled'] or choice.get('random_client') else None
    if not client:
        target.unlink(missing_ok=True)
        return {key: value for key, value in choice.items() if key != 'client'}
    client = settings(client)
    if 'portrait' in client:
        image = read_portrait(client.pop('portrait'))
        target.parent.mkdir(exist_ok=True)
        ImageOps.contain(image, (512, 512), Image.Resampling.LANCZOS).save(target)
        client['portrait_asset'] = PORTRAIT
    elif 'portrait_asset' in client:
        if not target.is_file():
            raise DataError(f"{client['name']}: the packaged Darknet client portrait is missing")
    else:
        target.unlink(missing_ok=True)
    return {**choice, 'client': client}


def edit(parent, current, on_save):
    from tkinter import StringVar, Toplevel, filedialog, messagebox, ttk

    current = current or {}
    dialog = Toplevel(parent)
    dialog.title('Darknet client')
    dialog.transient(parent)
    dialog.columnconfigure(1, weight=1)
    name = StringVar(master=dialog, value=current.get('name', ''))
    portrait = StringVar(master=dialog, value=current.get('portrait', ''))
    packaged = StringVar(master=dialog, value='Using the portrait from the imported mod.' if current.get('portrait_asset') else '')
    ttk.Label(dialog, text='Client name').grid(row=0, column=0, sticky='w', padx=12, pady=(12, 4))
    entry = ttk.Entry(dialog, textvariable=name, width=45)
    entry.grid(row=0, column=1, columnspan=2, sticky='ew', padx=(0, 12), pady=(12, 4))
    ttk.Label(dialog, text='Portrait PNG (optional)').grid(row=1, column=0, sticky='w', padx=12, pady=4)
    ttk.Entry(dialog, textvariable=portrait, state='readonly').grid(row=1, column=1, sticky='ew')
    ttk.Label(dialog, textvariable=packaged).grid(row=2, column=1, sticky='w')

    def browse():
        path = filedialog.askopenfilename(parent=dialog, title='Choose a client portrait', filetypes=[('PNG images', '*.png')])
        if path:
            try:
                read_portrait(path)
            except DataError as error:
                messagebox.showerror('Darknet client', str(error), parent=dialog)
                return
            portrait.set(path)
            packaged.set('')

    def finish(profile):
        on_save(profile)
        dialog.destroy()

    def save():
        profile = {'name': name.get()}
        if portrait.get():
            profile['portrait'] = portrait.get()
        elif packaged.get():
            profile['portrait_asset'] = PORTRAIT
        try:
            profile = settings(profile)
        except DataError as error:
            messagebox.showerror('Darknet client', str(error), parent=dialog)
            return
        finish(profile)

    ttk.Button(dialog, text='Browse…', command=browse).grid(row=1, column=2, padx=(8, 12))
    buttons = ttk.Frame(dialog)
    buttons.grid(row=3, column=0, columnspan=3, sticky='ew', padx=12, pady=(8, 12))
    ttk.Button(buttons, text='Clear portrait', command=lambda: (portrait.set(''), packaged.set(''))).pack(side='left')
    ttk.Button(buttons, text='Use game client', command=lambda:finish(None)).pack(side='left', padx=8)
    ttk.Button(buttons, text='Save client', command=save).pack(side='right')
    ttk.Button(buttons, text='Cancel', command=dialog.destroy).pack(side='right', padx=8)
    dialog.bind('<Escape>', lambda _: dialog.destroy())
    dialog.grab_set()
    entry.focus_set()
