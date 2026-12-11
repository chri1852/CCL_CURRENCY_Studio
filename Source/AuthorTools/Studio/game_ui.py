"""Game settings, folder workflow, installation inventory and clean deployment UI."""
import json,threading
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import game_install,modular_game
class GameStudioMixin:
 def setup_game_controls(self):
  self.game_cache=self._workspace();self.last_build=None;self._game_busy=False
  self.settings_file=self.game_cache/'Settings.json'
  try:settings=json.loads(self.settings_file.read_text())
  except (OSError,ValueError):settings={}
  self.game_path=tk.StringVar(value=settings.get('game_folder',''))
  self.auto_install=tk.BooleanVar(value=settings.get('auto_install',False))
  ttk.Button(self.top_bar,text='Settings',command=self.game_settings).pack(side='right',padx=6)
  self.game_tab=ttk.Frame(self.tabs,padding=22);self.tabs.add(self.game_tab,text='  Game installation  ')
  ttk.Label(self.game_tab,text='Game installation',style='Heading.TLabel').pack(anchor='w')
  self.game_summary=tk.StringVar();ttk.Label(self.game_tab,textvariable=self.game_summary,wraplength=760).pack(fill='x',pady=12)
  bar=ttk.Frame(self.game_tab);bar.pack(fill='x',pady=6);self.game_buttons=[]
  for label,command in(('Refresh',self.refresh_installed),('Open selected pack',self.open_installed),('Install ZIPs…',self.install_archive),('Install latest build',self.install_latest),('Clean framework…',self.clean_mod)):
   button=ttk.Button(bar,text=label,command=lambda c=command:self.guarded(c));button.pack(side='left',padx=(0,6));self.game_buttons.append(button)
  table=ttk.Frame(self.game_tab);table.pack(fill='both',expand=True,pady=10)
  self.installed_tree=ttk.Treeview(table,columns=('currencies','notes','coins','action'),show='tree headings',selectmode='browse',height=8)
  self.installed_tree.heading('#0',text='Project Pack');self.installed_tree.column('#0',width=180)
  for name,title,width in(('currencies','Currencies',250),('notes','Banknotes',85),('coins','Coins',85)):
   self.installed_tree.heading(name,text=title);self.installed_tree.column(name,width=width,stretch=True)
  self.installed_tree.heading('action',text='Action');self.installed_tree.column('action',width=108,minwidth=108,stretch=False)
  scrollbar=ttk.Scrollbar(table,orient='vertical',command=self.installed_tree.yview)
  scrollbar.pack(side='right',fill='y')
  self.installed_tree.pack(side='left',fill='both',expand=True)
  self.pack_remove_buttons={};self._pack_layout_pending=False
  def scroll_changed(first,last):
   scrollbar.set(first,last);self.schedule_pack_buttons()
  self.installed_tree.configure(yscrollcommand=scroll_changed)
  self.installed_tree.bind('<Configure>',self.schedule_pack_buttons,add='+')
  self.installed_tree.bind('<Map>',self.schedule_pack_buttons,add='+')
  self.installed_tree.bind('<ButtonRelease-1>',self.schedule_pack_buttons,add='+')
  self.installed_tree.bind('<Double-1>',lambda event:self.guarded(self.open_installed) if self.installed_tree.identify_row(event.y) else None)
  options=ttk.Frame(self.build_content);options.grid(row=5,column=0,columnspan=2,sticky='w',pady=6)
  ttk.Checkbutton(options,text='Install automatically after build',variable=self.auto_install,command=self.save_game_settings).pack(side='left')
  self.refresh_installed()
 def save_game_settings(self):
  self.game_cache.mkdir(parents=True,exist_ok=True)
  target=self.settings_file;pending=target.with_suffix('.pending')
  pending.write_text(json.dumps({'game_folder':self.game_path.get(),'auto_install':self.auto_install.get()},indent=2));pending.replace(target)
 def game_settings(self):
  dialog=tk.Toplevel(self);dialog.title('Settings');dialog.transient(self);dialog.grab_set();dialog.columnconfigure(1,weight=1)
  path=tk.StringVar(value=self.game_path.get())
  ttk.Label(dialog,text='Cash Cleaner Simulator folder').grid(row=0,column=0,columnspan=3,sticky='w',padx=18,pady=12)
  ttk.Entry(dialog,textvariable=path,width=76).grid(row=1,column=0,columnspan=2,sticky='ew',padx=18)
  def browse():
   chosen=filedialog.askdirectory(parent=dialog,title='Choose the game folder',initialdir=path.get()or None)
   if chosen:path.set(chosen)
  ttk.Button(dialog,text='Browse...',command=browse).grid(row=1,column=2,padx=12)
  ttk.Label(dialog,text='Select the folder containing Binaries and Content. Settings and backups stay beside this editor.',wraplength=680).grid(row=2,column=0,columnspan=3,padx=18,pady=14)
  def save():
   try:
    folder=game_install.game_folder(path.get());self.game_path.set(str(folder));self.save_game_settings();self.refresh_installed();dialog.destroy()
   except Exception as e:messagebox.showerror('Settings',str(e),parent=dialog)
  ttk.Button(dialog,text='Save',command=save).grid(row=3,column=2,padx=12,pady=12)
 def require_game(self):
  if not self.game_path.get():raise ValueError('Choose the game folder in Settings first.')
  return game_install.game_folder(self.game_path.get())
 def refresh_installed(self):
  selected=self.installed_tree.selection()
  self.installed_packs={}
  for button in self.pack_remove_buttons.values():button.destroy()
  self.pack_remove_buttons.clear()
  self.installed_tree.delete(*self.installed_tree.get_children())
  if not self.game_path.get():self.game_summary.set('Choose your game folder in Settings.');return
  try:
   result=modular_game.inspect(self.game_path.get())
   for pack in result['packs']:
    identifier=pack['id'];self.installed_packs[identifier]=pack
    rows=pack.get('currencies',[])
    values=(pack.get('error') or ', '.join(row['code'] for row in rows),
            sum(row['banknotes'] for row in rows) if rows else '',sum(row['coins'] for row in rows) if rows else '')
    self.installed_tree.insert('','end',iid=identifier,text=identifier,values=values)
    button=ttk.Button(self.installed_tree,text='Remove',style='Compact.TButton',
                      command=lambda pack_id=identifier:self.guarded(lambda:self.remove_installed(pack_id)))
    if self._game_busy:button.state(['disabled'])
    self.pack_remove_buttons[identifier]=button
   if selected and selected[0] in self.installed_packs:self.installed_tree.selection_set(selected[0])
   status='Core installed' if result['core'] else 'Core installation is incomplete' if result['partial'] else 'Core is not installed'
   legacy='\nA combined Currency Framework installation was detected.' if result['legacy'] else ''
   self.game_summary.set(f"{result['game']}\n{status} · {len(result['packs'])} Project Packs"+legacy)
  except Exception as e:self.game_summary.set(str(e))
  self.schedule_pack_buttons()
 def schedule_pack_buttons(self,event=None):
  if self._pack_layout_pending:return
  self._pack_layout_pending=True
  self.installed_tree.after_idle(self.layout_pack_buttons)
 def layout_pack_buttons(self):
  self._pack_layout_pending=False
  tree=self.installed_tree
  for identifier,button in self.pack_remove_buttons.items():
   bounds=tree.bbox(identifier,'action')
   if bounds:
    x,y,width,height=bounds
    button.place(x=x+4,y=y+2,width=width-8,height=height-4)
   else:button.place_forget()
 def open_installed(self):
  if self._game_busy:return
  selected=self.installed_tree.selection()
  if not selected:raise ValueError('Select an installed Project Pack.')
  identifier=selected[0]
  if self.installed_packs[identifier].get('error'):raise ValueError(self.installed_packs[identifier]['error'])
  source=modular_game.open_project_base(self.require_game(),identifier,self.game_cache)
  self.new_package()
  self.base_path.set(str(source));self.load_base();self.release.set(identifier)
  self.status.set('Opened Project Pack '+identifier)
 def set_game_busy(self,busy):
  self._game_busy=busy;self.build_button.state(['disabled'if busy else'!disabled'])
  for b in (*self.game_buttons,*self.pack_remove_buttons.values()):b.state(['disabled'if busy else'!disabled'])
 def _game_operation(self,source=None,clean=False,remove_id=None):
  if self._game_busy:raise ValueError('Wait for the current build or installation to finish.')
  game=self.require_game();self.set_game_busy(True);self.progress.start(12)
  def worker():
   try:
    progress=lambda s:self.events.put(('progress',s))
    if remove_id is not None:
     result=modular_game.remove_project(game,remove_id,self.game_cache,progress)
    elif clean:
     result=game_install.clean(game,self.game_cache,progress)
    else:
     result=modular_game.deploy(game,source,self.game_cache,progress)
    self.events.put(('game-done',result))
   except Exception as e:self.events.put(('error',str(e)))
  threading.Thread(target=worker,daemon=True).start()
 def install_latest(self):
  if not self.last_build:raise ValueError('Build a Project Pack first.')
  self._game_operation((self.last_build['core_zip'],self.last_build['zip']))
 def install_archive(self):
  paths=filedialog.askopenfilenames(parent=self,title='Install Core or Project Pack ZIPs',filetypes=[('Mod ZIP','*.zip')])
  if paths:self._game_operation(paths)
 def clean_mod(self):
  self.require_game()
  if messagebox.askyesno('Clean Currency Framework','Remove Currency Framework and all of its native containers from this game?\n\nA backup will be kept. Saves and other mods will be preserved.',parent=self):self._game_operation(clean=True)
 def remove_installed(self,identifier):
  if self._game_busy:return
  self.require_game()
  if messagebox.askyesno('Remove Project Pack',f'Remove {identifier} from the game?\n\nCurrency Studio will back up the installed files.',parent=self):
   self._game_operation(remove_id=identifier)
 def finished_build(self,result):
  self.last_build=result
  self.log.insert('end','\nCore ZIP: '+result['core_zip']+'\nProject Pack ZIP: '+result['zip']+'\n')
  if result.get('install_error'):self.status.set('Project Pack built; installation failed: '+result['install_error']);messagebox.showwarning('Installation failed',result['install_error'],parent=self)
  else:self.status.set('Built and installed successfully.'if result.get('installation')else'Project Pack ZIP ready.')
  self.refresh_installed()
 def finished_game(self,result):
  self.refresh_installed()
  operation=result['operation']
  status=f"Removed Project Pack {result['id']}." if operation=='remove-project' else 'Installed.' if operation=='install' else 'Mod removed.'
  self.status.set(status+' Backup: '+result['backup']);self.log.insert('end','\nBackup: '+result['backup']+'\n')
