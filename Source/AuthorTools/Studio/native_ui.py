"""Game-currency editing uses the existing banknote editor with fixed identities."""
import tkinter as tk
from tkinter import ttk
import native_currencies
class NativeCurrencyMixin:
 def setup_native_controls(self):
  self.keep_native_uv=tk.BooleanVar(value=False);self.native_value=tk.StringVar()
  self.keep_native_uv.trace_add('write',self.queue_preview)
  ttk.Button(self.currency_sidebar,text='Edit game currency...',command=lambda:self.guarded(self.choose_native_currency)).pack(fill='x',pady=8)
  self.native_bar=ttk.LabelFrame(self.notes_list_panel,text='Game banknote',padding=6);self.native_bar.columnconfigure(0,weight=1)
  self.native_picker=ttk.Combobox(self.native_bar,textvariable=self.native_value,state='readonly',width=8);self.native_picker.grid(row=0,column=0,sticky='ew')
  ttk.Button(self.native_bar,text='Replace images',command=lambda:self.guarded(self.replace_native_note)).grid(row=1,column=0,sticky='ew',pady=(6,0))
  ttk.Label(self.native_bar,text='Other game notes stay unchanged. Use + Banknote for a new value.',style='Muted.TLabel',wraplength=130).grid(row=2,column=0,sticky='w',pady=(6,0))
  self.native_uv_toggle=ttk.Checkbutton(self.notes_editor,text='Keep the original game UV artwork',variable=self.keep_native_uv,command=self.native_uv_changed)
  self.native_uv_toggle.grid(row=11,column=1,sticky='w',pady=8);self.native_uv_toggle.grid_remove()
 def choose_native_currency(self):
  window=tk.Toplevel(self);window.title('Edit game currency');window.transient(self);window.grab_set()
  value=tk.StringVar(value='USD');ttk.Label(window,text='Change artwork or add denominations inside an existing game currency.\nExisting values, exchange rates and T3 currency identity are preserved.',wraplength=520).pack(padx=20,pady=16)
  ttk.Combobox(window,textvariable=value,values=tuple(native_currencies.CATALOG),state='readonly').pack(padx=20,pady=8)
  def choose():
   code=value.get();window.destroy();self.guarded(lambda:self.edit_native_currency(code))
  ttk.Button(window,text='Edit',command=choose).pack(pady=16)
 def edit_native_currency(self,code):
  self.store_currency()
  for i,p in enumerate(self.currencies):
   if p.get('native')and p['code']==code:self.show_currency(i);self.tabs.select(self.notes_tab);return
  for i,p in enumerate(self.base_packs()):
   if p.get('native')and p['code']==code:
    self.composition.selection_set('base:'+str(i));self.edit_base_currency();self.tabs.select(self.notes_tab);return
  self.currencies.append(native_currencies.draft(code));self.show_currency(len(self.currencies)-1);self.tabs.select(self.notes_tab);self.refresh_composition();self.refresh_quests()
 def update_native_controls(self):
  p=self.editing_currency();native=bool(p and p.get('native'))
  for key in('name','symbol','usd_rate'):self.identity_entries[key].state(['disabled'if native else'!disabled'])
  if native:
   for key in('id','code','series'):self.identity_entries[key].state(['disabled'])
   values=native_currencies.CATALOG[p['code']]['values'];self.native_picker.configure(values=list(map(str,values)))
   if self.native_value.get()not in list(map(str,values)):self.native_value.set(str(values[0]))
   self.native_bar.pack(fill='x',pady=8,before=self.note_list)
   note=p['notes'][self.note_index]if self.note_index is not None and self.note_index<len(p['notes'])else{}
   if note.get('value')in values:self.native_uv_toggle.grid()
   else:self.native_uv_toggle.grid_remove();self.keep_native_uv.set(False)
   self.status.set(p['code']+' game currency: edit only the notes you want to replace or add. Default notes remain in the game.')
  else:self.native_bar.pack_forget();self.native_uv_toggle.grid_remove();self.keep_native_uv.set(False)
 def replace_native_note(self):
  p=self.editing_currency()
  if not p or not p.get('native'):return
  self.store_note();value=int(self.native_value.get())
  for i,note in enumerate(p['notes']):
   if note['value']==value and not note.get('collectible',False):self.show_note(i);return
  p['notes'].append({'value':value,'no_uv':False,'keep_native_uv':True});self.show_note(len(p['notes'])-1)
 def native_uv_changed(self):
  if self.keep_native_uv.get():self.no_uv.set(False)
