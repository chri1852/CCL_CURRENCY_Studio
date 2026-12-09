"""Author optional branching conversations for the native phone Messenger."""
import hashlib
import struct

from currency_data import DataError

FOLDER = '/Game/Core/Dialogue/Charts/CurrencyFramework'

def _text(value, label):
    if isinstance(value, str):
        value = value.strip()
        if value and all(char.isprintable() or char == '\n' for char in value):
            if len(value.encode('utf-16-le')) // 2 <= 500:
                return value
    raise DataError(f'{label} must contain 1–500 characters.')


def _legacy_messages(value):
    if set(value) == {'message', 'reply'}:
        value = {'message': value['message'], 'replies': [{'text': value['reply']}]}
    if set(value) == {'message', 'replies'}:
        value = {'opening': [{'speaker': 'client', 'text': value['message']}], 'replies': value['replies']}
    if set(value) != {'opening', 'replies'} or not isinstance(value['opening'], list):
        raise DataError('Invalid phone conversation.')
    replies = value['replies']
    if not isinstance(replies, list):
        raise DataError('Add at least one reply to each player choice.')
    choices = []
    for reply in replies:
        if not isinstance(reply, dict) or 'text' not in reply or reply.keys() - {'text', 'messages', 'follow_up'}:
            raise DataError('Invalid player reply.')
        messages = reply.get('messages', [])
        if 'follow_up' in reply:
            follow_up = reply['follow_up']
            if not isinstance(follow_up, str) or 'messages' in reply:
                raise DataError('Invalid client follow-up.')
            if follow_up.strip():
                messages = [{'speaker': 'client', 'text': follow_up}]
        choices.append({'text': reply['text'], 'messages': messages})
    return value['opening'] + [{'choices': choices}]


def settings(value):
    if not isinstance(value, dict):
        raise DataError('Invalid phone conversation.')
    messages = value['messages'] if set(value) == {'messages'} else _legacy_messages(value)
    messages = _messages(messages)
    if not messages or messages[0].get('speaker') != 'client':
        raise DataError('Start the conversation with a client message.')
    return {'messages': messages}


def _messages(rows):
    if not isinstance(rows, list):
        raise DataError('Invalid conversation messages.')
    result = []
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise DataError('Invalid conversation message.')
        if set(row) == {'choices'}:
            if not isinstance(row['choices'], list) or not row['choices']:
                raise DataError('Add at least one reply to each player choice.')
            choices = []
            for j, reply in enumerate(row['choices'], 1):
                if not isinstance(reply, dict) or 'text' not in reply or reply.keys() - {'text', 'messages'}:
                    raise DataError('Invalid player reply.')
                option = {'text': _text(reply['text'], f'Reply {j}')}
                messages = _messages(reply.get('messages', []))
                if messages:
                    option['messages'] = messages
                choices.append(option)
            result.append({'choices': choices})
        elif set(row) == {'end'} and row['end'] is True:
            result.append({'end': True})
        elif set(row) == {'speaker', 'text'} and row['speaker'] in ('client', 'player'):
            result.append({'speaker': row['speaker'], 'text': _text(row['text'], f'Message {i}')})
        else:
            raise DataError('Invalid conversation message.')
    return result


def asset_path(key, number):
    name = f'DA_CFChat_{key}_C{number}'
    return f'{FOLDER}/{name}.{name}'


def _reply_asset(root, path):
    package, name = root.split('.')
    # Keep the existing first-level asset names. Hash deeper paths to keep
    # the generated file name bounded even for long branches.
    suffix = f'Reply{path[0]}' if len(path) == 1 else 'Branch' + hashlib.sha256(
        '.'.join(map(str, path)).encode()).hexdigest()[:24]
    return f'{package}_{suffix}.{name}_{suffix}'


def _until_end(messages):
    for i, row in enumerate(messages):
        if row.get('end'):
            return messages[:i]
    return messages


def _charts(chat, root):
    pending = [(root, (), _until_end(chat['messages']))]
    # Reuse a chart when replies reach the same remaining authored nodes.
    scheduled = {}
    while pending:
        asset, path, messages = pending.pop()
        cues = []
        route = None
        for index, row in enumerate(messages):
            if 'choices' in row:
                replies = []
                tail = messages[index + 1:]
                for i, option in enumerate(row['choices'], 1):
                    continuation = _until_end(option.get('messages', []) + tail)
                    if not continuation:
                        replies.append('')
                        continue
                    identity = tuple(map(id, continuation))
                    target = scheduled.get(identity)
                    if target is None:
                        option_path = path + (i,)
                        target = _reply_asset(root, option_path)
                        scheduled[identity] = target
                        pending.append((target, option_path, continuation))
                    replies.append(target)
                if any(replies):
                    route = {'asset': asset, 'cue': len(cues), 'replies': replies}
                cues.append((1, [option['text'] for option in row['choices']], 'reply'))
                break
            else:
                field = 'follow_up' if path else 'message'
                if cues:
                    field = f'{field}/{len(cues) + 1}'
                cues.append((2 if row['speaker'] == 'client' else 1, [row['text']], field))
        yield asset, cues, route


def routes(chat, asset):
    return [route for _, _, route in _charts(chat, asset) if route]


def _string(text):
    if text.isascii():
        raw = text.encode('ascii') + b'\0'
        return struct.pack('<i', len(raw)) + raw
    raw = text.encode('utf-16-le') + b'\0\0'
    return struct.pack('<i', -(len(raw) // 2)) + raw


def _cue(speaker, options, asset, field):
    # Unversioned DialogueCue data. Messenger displays all TextOptions on a
    # player cue and records which option the player selected.
    header = b'\x00\x07' if speaker == 2 else b'\x80\x07'
    texts = []
    for i, text in enumerate(options):
        identity = field if i == 0 else f'{field}/{i + 1}'
        key = hashlib.sha256(f'{asset}/{identity}'.encode()).hexdigest()[:32].upper()
        texts.append(struct.pack('<IBI', 0, 0, 1) + b'\x00' + _string(key) + _string(text))
    return (header + bytes((speaker,)) + struct.pack('<I', len(texts))
            + b''.join(texts) + struct.pack('<I', 1) + bytes(20))


def write_assets(root, chapter):
    for asset, cues, _ in _charts(chapter['phone_chat'], chapter['chat_asset']):
        _write_chart(root, asset, cues)


def _write_chart(root, asset, cues):
    package, name = asset.split('.')
    target = root / package.removeprefix('/Game/')
    target.parent.mkdir(parents=True, exist_ok=True)
    # The quest supplies the client override when starting the conversation.
    body = (bytes.fromhex('000000000203') + struct.pack('<I', len(cues))
            + b''.join(_cue(speaker, texts, asset, field) for speaker, texts, field in cues)
            + bytes(4))
    names = ('None', name, package, '/Script/CoreUObject', 'Package',
             '/Script/CashCleanerSim', 'Class', 'DialogueChart', 'Default__DialogueChart')
    name_map = b''.join(_string(n) + bytes(4) for n in names)
    imports = b''.join(struct.pack('<8i', kind, 0, cls, 0, outer, obj, 0, 0)
                       for kind, cls, outer, obj in ((3, 6, -3, 7), (5, 7, -3, 8), (3, 4, 0, 5)))

    # UE5.4 legacy package summary and one native data-asset export.
    package_name = _string(package)
    name_offset = 32 + len(package_name) + 180
    import_offset = name_offset + len(name_map)
    export_offset = import_offset + len(imports)
    depends_offset = export_offset + 96
    header_size = export_offset + 112
    summary = [0] * 45
    for index, value in {
        0: 0x80042200, 1: len(names), 2: name_offset, 4: import_offset,
        7: 1, 8: export_offset, 9: 3, 10: import_offset, 11: depends_offset,
        20: 1, 21: 1, 22: len(names), 34: depends_offset + 4,
        35: header_size + len(body), 39: 2, 40: depends_offset + 8,
        41: 3, 42: 0xffffffff, 43: 0xffffffff, 44: 0xffffffff,
    }.items():
        summary[index] = value
    export = bytearray(112)
    struct.pack_into('<7iqq', export, 0, -1, 0, -2, 0, 1, 0, 11, len(body), header_size)
    struct.pack_into('<i', export, 68, 1)
    struct.pack_into('<i', export, 88, 2)
    struct.pack_into('<ii', export, 104, -1, -2)
    header = (struct.pack('<Ii5iI', 0x9e2a83c1, -8, 0, 0, 0, 0, 0, header_size)
              + package_name + struct.pack('<45I', *summary) + name_map + imports + export)
    assert len(header) == header_size
    target.with_suffix('.uasset').write_bytes(header)
    target.with_suffix('.uexp').write_bytes(body + struct.pack('<I', 0x9e2a83c1))


def edit(parent, current, on_save):
    from tkinter import Text, Toplevel, messagebox, ttk

    had_chat = bool(current)
    current = settings(current) if had_chat else {'messages': [{'speaker': 'client', 'text': ''}]}
    dialog = Toplevel(parent)
    dialog.title('Quest phone chat')
    dialog.transient(parent)
    dialog.columnconfigure(0, weight=1)
    dialog.rowconfigure(1, weight=1)
    dialog.minsize(640, 450)

    ttk.Label(dialog, text='Expand a reply to see its branch. Afterward, the chat resumes below the choice unless it reaches End chat.',
              wraplength=600).grid(
        row=0, column=0, sticky='w', padx=12, pady=(12, 4))
    view = ttk.Frame(dialog)
    view.grid(row=1, column=0, sticky='nsew', padx=12)
    view.columnconfigure(0, weight=1)
    view.rowconfigure(0, weight=1)
    tree = ttk.Treeview(view, columns=('message',), selectmode='browse', height=13)
    tree.heading('#0', text='Conversation')
    tree.column('#0', width=230, minwidth=140, stretch=False)
    tree.heading('message', text='Message')
    tree.column('message', width=430, minwidth=180)
    tree.grid(row=0, column=0, sticky='nsew')
    scroll = ttk.Scrollbar(view, orient='vertical', command=tree.yview)
    scroll.grid(row=0, column=1, sticky='ns')
    tree.configure(yscrollcommand=scroll.set)
    labels = {'root': 'Start', 'client': 'Client', 'player': 'Player', 'choice': 'Player choice', 'reply': 'Reply option',
              'end': 'End chat'}
    text_rows = {'client', 'player', 'reply'}
    texts = {}

    actions = ttk.Frame(dialog)
    actions.grid(row=2, column=0, sticky='w', padx=12, pady=(6, 0))
    tools = ttk.Frame(dialog)
    tools.grid(row=3, column=0, sticky='w', padx=12, pady=(4, 0))
    details = ttk.LabelFrame(dialog, text='Selected message', padding=6)
    details.grid(row=4, column=0, sticky='ew', padx=12, pady=(8, 0))
    body = Text(details, width=62, height=3, wrap='word')
    body.pack(fill='x')

    def kind(item):
        return tree.item(item, 'tags')[0]

    def preview(text):
        return ' '.join(text.split())

    def insert(parent_item, row_kind, text='', index='end'):
        item = tree.insert(parent_item, index, text=labels[row_kind], tags=(row_kind,),
                           values=(preview(text),), open=True)
        if row_kind in text_rows:
            texts[item] = text
        return item

    def populate(parent_item, rows):
        for row in rows:
            if 'choices' in row:
                choice = insert(parent_item, 'choice')
                for option in row['choices']:
                    reply = insert(choice, 'reply', option['text'])
                    populate(reply, option.get('messages', []))
            elif row.get('end'):
                insert(parent_item, 'end')
            else:
                insert(parent_item, row['speaker'], row['text'])

    root = insert('', 'root')
    populate(root, current['messages'])
    selected = None

    def store():
        if selected in texts:
            texts[selected] = body.get('1.0', 'end-1c')
            tree.item(selected, values=(preview(texts[selected]),))

    def sequence(item):
        return item if kind(item) in ('root', 'reply') else tree.parent(item)

    def choice_for(item):
        if kind(item) == 'choice':
            return item
        if kind(item) == 'reply':
            return tree.parent(item)
        return None

    def can_move(item, delta):
        parent_item = tree.parent(item)
        if not parent_item:
            return False
        target = tree.index(item) + delta
        return 0 <= target < len(tree.get_children(parent_item))

    def show(item):
        nonlocal selected
        selected = item
        tree.selection_set(selected)
        tree.focus(selected)
        tree.see(selected)
        enabled = selected in texts
        body.configure(state='normal')
        body.delete('1.0', 'end')
        if enabled:
            body.insert('1.0', texts[selected])
        else:
            body.configure(state='disabled')
        details.configure(text=labels[kind(item)] if enabled else 'Selected message')
        add_reply_button.configure(state='normal' if choice_for(item) else 'disabled')
        delete_button.configure(state='normal' if item != root else 'disabled')
        up.configure(state='normal' if can_move(item, -1) else 'disabled')
        down.configure(state='normal' if can_move(item, 1) else 'disabled')

    def select(_):
        selection = tree.selection()
        if selection and selection[0] != selected:
            store()
            show(selection[0])

    def insertion_index():
        return 'end' if kind(selected) in ('root', 'reply') else tree.index(selected) + 1

    def add_step(row_kind):
        store()
        show(insert(sequence(selected), row_kind, index=insertion_index()))
        if row_kind in text_rows:
            body.focus_set()

    def add_choice():
        store()
        choice = insert(sequence(selected), 'choice', index=insertion_index())
        show(insert(choice, 'reply'))
        body.focus_set()

    def add_reply():
        store()
        show(insert(choice_for(selected), 'reply'))
        body.focus_set()

    def delete():
        parent_item = tree.parent(selected)
        if tree.get_children(selected) and not messagebox.askyesno(
                'Remove branch', 'Remove this branch and all of its messages?', parent=dialog):
            return
        tree.delete(selected)
        show(parent_item)

    def move(delta):
        store()
        tree.move(selected, tree.parent(selected), tree.index(selected) + delta)
        show(selected)

    ttk.Button(actions, text='Add client message', command=lambda: add_step('client')).pack(side='left')
    ttk.Button(actions, text='Add player message', command=lambda: add_step('player')).pack(side='left', padx=4)
    ttk.Button(actions, text='Add choice', command=add_choice).pack(side='left')
    add_reply_button = ttk.Button(actions, text='Add reply option', command=add_reply)
    add_reply_button.pack(side='left', padx=4)
    ttk.Button(actions, text='End chat', command=lambda: add_step('end')).pack(side='left')
    up = ttk.Button(tools, text='Move up', command=lambda: move(-1))
    up.pack(side='left')
    down = ttk.Button(tools, text='Move down', command=lambda: move(1))
    down.pack(side='left', padx=4)
    delete_button = ttk.Button(tools, text='Remove selected', command=delete)
    delete_button.pack(side='left')
    tree.bind('<<TreeviewSelect>>', select)
    show(tree.get_children(root)[0])

    def read(parent_item):
        rows = []
        for item in tree.get_children(parent_item):
            if kind(item) == 'choice':
                rows.append({'choices': [{'text': texts[reply], 'messages': read(reply)}
                                         for reply in tree.get_children(item)]})
            elif kind(item) == 'end':
                rows.append({'end': True})
            else:
                rows.append({'speaker': kind(item), 'text': texts[item]})
        return rows

    def finish(value):
        on_save(value)
        dialog.destroy()

    def save():
        store()
        try:
            value = settings({'messages': read(root)})
        except DataError as error:
            messagebox.showerror('Quest phone chat', str(error), parent=dialog)
            return
        finish(value)

    buttons = ttk.Frame(dialog)
    buttons.grid(row=5, column=0, sticky='ew', padx=12, pady=(8, 12))
    if had_chat:
        ttk.Button(buttons, text='Remove chat', command=lambda: finish(None)).pack(side='left')
    ttk.Button(buttons, text='Save chat', command=save).pack(side='right')
    ttk.Button(buttons, text='Cancel', command=dialog.destroy).pack(side='right', padx=8)
    dialog.bind('<Escape>', lambda _: dialog.destroy())
    dialog.grab_set()
    body.focus_set()
