"""Inline amount and denomination editor for a selected story chapter."""
from tkinter import StringVar, messagebox, ttk

import coin_data
from story_data import coin_rows
from currency_data import DataError

AUTOMATIC = 'Automatic Amount'
ANY = 'Any Denomination'
RANDOM = 'Random Denomination'


class RequirementsTable(ttk.Frame):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.on_save = on_save
        self.rows = []
        self.denominations = {}
        self.coin_only = False
        self.columnconfigure(0, weight=1)

        table = self.table = ttk.Treeview(self, columns=('amount', 'denomination', 'action'),
                                         show='headings', height=2, selectmode='browse')
        table.heading('amount', text='Amount')
        table.heading('denomination', text='Denomination')
        table.column('amount', width=145)
        table.column('denomination', width=180)
        table.column('action', width=36, minwidth=36, stretch=False)
        self.row_buttons = {}
        self.layout_pending = False
        table.grid(row=0, column=0, sticky='nsew')
        scroll = ttk.Scrollbar(self, orient='vertical', command=table.yview)
        scroll.grid(row=0, column=1, sticky='ns')
        def on_scroll(first, last):
            scroll.set(first, last)
            self.queue_button_layout()

        table.configure(yscrollcommand=on_scroll)
        table.bind('<Configure>', self.queue_button_layout)

        controls = ttk.Frame(self)
        controls.grid(row=0, column=2, sticky='w', padx=(8, 0))
        self.denomination = ttk.Combobox(controls, width=18, state='readonly')
        self.amount_text = StringVar(master=self)
        validate = self.register(lambda value: not value or (value.isascii() and value.isdecimal()))
        self.amount = ttk.Entry(controls, textvariable=self.amount_text, width=17,
                                validate='key', validatecommand=(validate, '%P'))
        ttk.Label(controls, text='Denomination').grid(row=0, column=0, sticky='w')
        ttk.Label(controls, text='Amount').grid(row=0, column=1, sticky='w')
        self.denomination.grid(row=1, column=0, padx=(0, 4))
        self.amount.grid(row=1, column=1)
        self.update_button = ttk.Button(controls, text='Update row', command=self.update_row)
        self.update_button.grid(row=2, column=0, sticky='w', pady=(4, 0))
        self.add_button = ttk.Button(controls, text='Add row', command=self.add)
        self.add_button.grid(row=2, column=1, sticky='w', pady=(4, 0))
        self.amount.bind('<Return>', lambda _: self.update_row())
        table.bind('<<TreeviewSelect>>', self.select)
        self.load(None, None, {})

    def load(self, pack, chapter, override):
        self.coin_only = bool(chapter and chapter['kind'] == 'coins')
        self.denominations = {ANY: 'any', RANDOM: 'random'}
        self.rows = []
        if pack:
            if self.coin_only:
                for coin in coin_rows(pack):
                    self.denominations['Coin ' + coin_data.amount(coin)] = 'coin:' + coin_data.key(coin)
            else:
                notes = pack.get('denominations', pack.get('notes', []))
                for face in sorted({note['value'] for note in notes if not note.get('collectible', False)}):
                    self.denominations[f'{face:,}'] = face
            self.rows = [(row['denomination'], row['amount']) for row in override.get('requirements', [])]
            if not self.rows:
                self.rows = [(override.get('denomination', 'any'), override.get('amount'))]

        for button in self.row_buttons.values():
            button.destroy()
        self.row_buttons.clear()
        self.table.delete(*self.table.get_children())
        labels = {value: label for label, value in self.denominations.items()}
        for index, (denomination, amount) in enumerate(self.rows):
            label = labels.get(denomination, str(denomination))
            item = str(index)
            self.table.insert('', 'end', iid=item, values=(AUTOMATIC if amount is None else f'{amount:,}', label))
            self.row_buttons[item] = ttk.Button(self.table, text='🗑', width=3,
                                                command=lambda index=index: self.commit('remove', index))
        self.queue_button_layout()
        if any(face not in ('any', 'random') for face, _ in self.rows):
            del self.denominations[ANY], self.denominations[RANDOM]
        self.denomination.configure(values=tuple(self.denominations), state='readonly' if pack else 'disabled')
        self.amount.configure(state='normal' if pack else 'disabled')
        self.update_button.configure(state='normal' if pack else 'disabled')
        self.add_button.configure(state='normal' if pack and not self.coin_only else 'disabled')
        if self.rows:
            self.table.selection_set('0')
        self.select()

    def queue_button_layout(self, _event=None):
        if not self.layout_pending:
            self.layout_pending = True
            self.after_idle(self.position_buttons)

    def position_buttons(self):
        self.layout_pending = False
        for item, button in self.row_buttons.items():
            bounds = self.table.bbox(item, 'action')
            if bounds:
                x, y, width, height = bounds
                button.place(x=x, y=y, width=width, height=height)
            else:
                button.place_forget()

    def select(self, _event=None):
        selected = self.table.selection()
        amount, denomination = self.table.item(selected[0], 'values') if selected else ('', '')
        self.amount_text.set('' if amount == AUTOMATIC else amount.replace(',', ''))
        self.denomination.set(denomination)

    def commit(self, action, index=None):
        if not self.rows:
            return
        try:
            rows = self.rows.copy()
            if action == 'remove':
                rows.pop(index)
            else:
                selected = self.table.selection()
                index = int(selected[0]) if selected else 0
                text = self.amount.get()
                denomination = self.denominations[self.denomination.get()]
                amount = int(text) if text else None
                if amount is not None and amount <= 0:
                    raise ValueError
                if amount is not None and type(denomination) is int and amount % denomination:
                    raise DataError(f'{amount:,} cannot be made with {denomination:,} banknotes. Enter a multiple of {denomination:,}.')
                row = (denomination, amount)
                if action == 'update':
                    rows[index] = row
                elif len(rows) == 1 and rows[0][0] in ('any', 'random'):
                    rows[0] = row
                else:
                    rows.append(row)
            self.on_save(self.settings(rows))
        except DataError as error:
            messagebox.showerror('Quest amounts', str(error), parent=self)
        except (KeyError, ValueError):
            messagebox.showerror('Quest amounts', 'Select a denomination and enter a positive whole amount, or leave the amount blank for Automatic Amount.', parent=self)

    def settings(self, rows):
        if not rows:
            return {}
        if not self.coin_only and all(type(face) is int and amount is not None for face, amount in rows):
            return {'requirements': [{'denomination': face, 'amount': amount} for face, amount in rows]}
        if len(rows) != 1:
            raise DataError('Enter a specific banknote and amount on every row when using multiple rows.')
        denomination, amount = rows[0]
        result = {} if denomination == 'any' else {'denomination': denomination}
        if amount is not None:
            result['amount'] = amount
        return result

    def add(self):
        self.commit('add')

    def update_row(self):
        self.commit('update')
