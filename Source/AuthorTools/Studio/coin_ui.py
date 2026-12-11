"""Currency-linked coin artwork editor with portable templates and previews."""
from pathlib import Path
from ui_widgets import widget_under_pointer
from tkinter import ttk,filedialog,StringVar,messagebox
from PIL import Image,ImageTk,ImageOps
import coin_artwork as coins
import coin_data,scanner_colors

class CoinEditor:
 def __init__(self,app):
  self.app=app;self.currency=None;self.index=None;self.loading=False;self.photos={};self.preview_images={};self.selection_keys={}
  self.tab=ttk.Frame(app.tabs,padding=18);app.tabs.insert(app.collection_frame_tab,self.tab,text='  Coins  ')
  ttk.Label(self.tab,text='Coin artwork',style='Heading.TLabel').pack(anchor='w',pady=(0,8))
  ttk.Label(self.tab,text='Choose a native shape and your artwork. Builds include monetary coins, native piles and labelled rolls.',style='Muted.TLabel',wraplength=810).pack(anchor='w',pady=(0,10))
  split=ttk.Panedwindow(self.tab,orient='horizontal');split.pack(fill='both',expand=True)
  left=ttk.Frame(split,padding=(0,0,12,0));split.add(left,weight=0)
  ttk.Button(left,text='+ Coin',command=lambda:app.guarded(self.add)).pack(fill='x',pady=(0,8))
  self.list=ttk.Treeview(left,show='headings',columns=('value',),height=12,selectmode='browse');self.list.heading('value',text='Value');self.list.column('value',width=95,minwidth=75,stretch=True)
  scroll=ttk.Scrollbar(left,orient='vertical',command=self.list.yview);self.list.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');self.list.pack(fill='both',expand=True)
  self.list.bind('<<TreeviewSelect>>',self.select)
  right=ttk.Frame(split);split.add(right,weight=1)
  import tkinter as tk
  self.canvas=tk.Canvas(right,bg='#eef3f5',highlightthickness=0)
  scroll=ttk.Scrollbar(right,orient='vertical',command=self.canvas.yview);scroll.pack(side='right',fill='y');self.canvas.pack(side='left',fill='both',expand=True);self.canvas.configure(yscrollcommand=scroll.set)
  self.details=ttk.Frame(self.canvas,padding=(8,0,12,12));window=self.canvas.create_window((0,0),window=self.details,anchor='nw')
  self.details.bind('<Configure>',lambda e:self.canvas.configure(scrollregion=self.canvas.bbox('all')))
  self.canvas.bind('<Configure>',lambda e:self.canvas.itemconfigure(window,width=max(610,e.width)))
  self.value=StringVar(master=app);self.shape=StringVar(master=app);self.paths={p:StringVar(master=app)for p in coins.SIDES}
  self.height_paths={p:StringVar(master=app)for p in ['front','back']};self.height_labels={}
  self.shape_labels={r['title']:k for k,r in coins.catalogue().items()}
  top=ttk.Frame(self.details);top.pack(fill='x',pady=(0,12));top.columnconfigure(1,weight=1)
  ttk.Label(top,text='Value').grid(row=0,column=0,sticky='w',pady=(0,4));ttk.Label(top,text='Shape').grid(row=0,column=1,sticky='w',pady=(0,4))
  ttk.Entry(top,textvariable=self.value,width=10).grid(row=1,column=0,sticky='w',padx=(0,16))
  self.picker=ttk.Combobox(top,textvariable=self.shape,values=list(self.shape_labels),state='readonly',width=32);self.picker.grid(row=1,column=1,sticky='ew')
  ttk.Button(top,text='Remove',command=lambda:app.guarded(self.remove)).grid(row=1,column=2,padx=(14,0))
  self.scanner_band=StringVar(master=app)
  ttk.Label(top,text='Scanner band color').grid(row=2,column=0,sticky='w',pady=(8,0))
  scanner_colors.field(top,self.scanner_band,'Scanner band color').grid(row=2,column=1,sticky='w',pady=(8,0))
  self.scanner_background=StringVar(master=app)
  ttk.Label(top,text='Scanner background color').grid(row=3,column=0,sticky='w',pady=(4,0))
  scanner_colors.field(top,self.scanner_background,'Scanner background color').grid(row=3,column=1,sticky='w',pady=(4,0))
  for variable in (self.scanner_band,self.scanner_background):variable.trace_add('write',self.store_scanner_colors)
  shape_row=ttk.Frame(self.details);shape_row.pack(fill='x',pady=(0,12))
  self.shape_preview=ttk.Label(shape_row,background='#e0e9ed');self.shape_preview.pack(side='left',padx=(0,12))
  info=ttk.Frame(shape_row);info.pack(side='left',fill='x',expand=True)
  ttk.Label(info,text='15 native shapes · holes and outer contours come from the model.',style='Muted.TLabel',wraplength=440).pack(anchor='w')
  ttk.Button(info,text='View template / Save…',command=lambda:app.guarded(self.examples)).pack(anchor='w',pady=(8,0))
  reliefrow=ttk.Frame(self.details);reliefrow.pack(fill='x',pady=(0,12))
  self.generate_height_button=ttk.Button(reliefrow,text='Generate heights from pictures',command=lambda:app.guarded(self.generate_heights));self.generate_height_button.grid(row=0,column=0,sticky='w',padx=(0,8))
  ttk.Button(reliefrow,text='Relief strength / preview…',command=lambda:app.guarded(self.relief)).grid(row=0,column=1,sticky='w')
  self.relief_status=StringVar(master=app);ttk.Label(reliefrow,textvariable=self.relief_status,style='Muted.TLabel').grid(row=1,column=0,columnspan=2,sticky='w',pady=(6,0))
  cards=ttk.Frame(self.details);cards.pack(fill='x');cards.columnconfigure(0,weight=1);cards.columnconfigure(1,weight=1)
  self.labels={}
  for part,row,col in [('front',0,0),('back',0,1),('rim',1,0)]:
   box=ttk.LabelFrame(cards,text=part.title()+(' (optional)'if part=='rim'else''),padding=10)
   box.grid(row=row,column=col,columnspan=2 if part=='rim'else 1,sticky='nsew',padx=(0,8)if part=='front'else(0,0),pady=(0,10));box.columnconfigure(0,weight=1)
   ttk.Entry(box,textvariable=self.paths[part],state='readonly',width=12).grid(row=0,column=0,sticky='ew')
   ttk.Button(box,text='Browse…',command=lambda p=part:app.guarded(lambda:self.choose(p))).grid(row=0,column=1,padx=(6,0))
   ttk.Button(box,text='Clear',command=lambda p=part:self.paths[p].set('')).grid(row=0,column=2,padx=(6,0))
   text='2048 × 2048 px · native atlas · 1:1 · use the rim template'if part=='rim'else'1024 × 1024 px recommended · 1:1 · PNG with transparency'
   ttk.Label(box,text=text,style='Muted.TLabel',wraplength=550 if part=='rim'else 270).grid(row=1,column=0,columnspan=3,sticky='w',pady=6)
   label=ttk.Label(box,background='#e0e9ed',anchor='center');label.grid(row=2,column=0,columnspan=3,sticky='ew');self.labels[part]=label
   label.bind('<Button-1>',lambda e,p=part:self.open_preview(p))
   if part!='rim':
    ttk.Separator(box).grid(row=3,column=0,columnspan=3,sticky='ew',pady=(10,8))
    ttk.Label(box,text='Height '+part.title()+' (optional)').grid(row=4,column=0,columnspan=3,sticky='w',pady=(0,4))
    ttk.Entry(box,textvariable=self.height_paths[part],state='readonly',width=12).grid(row=5,column=0,sticky='ew')
    ttk.Button(box,text='Browse…',command=lambda p=part:app.guarded(lambda:self.choose_height(p))).grid(row=5,column=1,padx=(6,0))
    ttk.Button(box,text='Clear',command=lambda p=part:self.height_paths[p].set('')).grid(row=5,column=2,padx=(6,0))
    ttk.Label(box,text='Grayscale image · 1024 × 1024 recommended\nLight = raised · dark = recessed · empty = flat',style='Muted.TLabel').grid(row=6,column=0,columnspan=3,sticky='w',pady=6)
    height_label=ttk.Label(box,background='#e0e9ed',anchor='center');height_label.grid(row=7,column=0,columnspan=3,sticky='ew');self.height_labels[part]=height_label
    height_label.bind('<Button-1>',lambda e,p=part:self.open_preview('height_'+p))
  from coin_roll_ui import RollWrappers
  self.roll_wrappers=RollWrappers(self,self.details)
  ttk.Button(self.details,text='Export artwork atlas…',command=lambda:app.guarded(self.export)).pack(anchor='w',pady=(0,8))
  self.hint=StringVar(master=app);ttk.Label(self.details,textvariable=self.hint,style='Muted.TLabel',wraplength=700).pack(anchor='w')
  self.value.trace_add('write',self.changed)
  self.shape.trace_add('write',self.changed)
  for variable in self.paths.values():variable.trace_add('write',self.changed)
  for variable in self.height_paths.values():variable.trace_add('write',self.height_changed)
  def wheel(event):
   widget=widget_under_pointer(app,event)
   if widget is not None and str(widget).startswith(str(self.details))and not isinstance(widget,ttk.Combobox):
    self.canvas.yview_scroll(-int(event.delta/120),'units');return 'break'
  app.bind_all('<MouseWheel>',wheel,add='+')
  self.load(None)

 def load(self,currency):
  self.currency=currency;self.index=None;self.refresh();self.show(0 if currency and coins.rows(currency)else None)

 def refresh(self):
  self.list.delete(*self.list.get_children())
  for i,c in enumerate(coins.rows(self.currency)if self.currency else[]):self.list.insert('','end',iid=str(i),values=(c.get('value',''),))

 def current(self):
  rows=coins.rows(self.currency)if self.currency else[]
  return rows[self.index]if self.index is not None and self.index<len(rows)else None

 def show(self,index):
  self.loading=True;self.index=index;coin=self.current()or{}
  self.scanner_band.set(coin.get('scanner_colors',{}).get('border',''))
  self.scanner_background.set(coin.get('scanner_colors',{}).get('background',''))
  self.value.set(coin.get('value',''));shape=coin.get('shape',next(iter(coins.catalogue())))
  self.shape.set(coins.catalogue()[shape]['title'])
  for p,v in self.paths.items():v.set(coin.get(p,''))
  for p,v in self.height_paths.items():v.set(coin.get('relief',{}).get('height_'+p,''))
  if index is not None:self.list.selection_set(str(index))
  self.loading=False;self.draw()

 def store_scanner_colors(self,*_):
  if self.loading:return
  coin=self.current()
  if coin is not None:scanner_colors.store(coin,self.scanner_band.get().strip(),self.scanner_background.get().strip())

 def select(self,event=None):
  selected=self.list.selection()
  if selected and int(selected[0])!=self.index:self.show(int(selected[0]))

 def add(self):
  if self.app.editing_currency()is None:self.app.add_currency()
  self.currency=self.app.editing_currency();rows=self.currency.setdefault('coins',[])
  used={coin_data.minor(c)for c in rows};n=10
  while n in used:n+=1
  rows.append(dict(value=str(n/100),shape=next(iter(coins.catalogue())),front='',back='',rim=''))
  if self.app.editing_base and self.currency['id']in self.app.base_selection:
   choice=self.app.base_selection[self.currency['id']]
   if 'coins'in choice:choice['coins'].append(coin_data.key(rows[-1]))
  self.refresh();self.show(len(rows)-1);self.app.refresh_list();self.app.tabs.select(self.tab)

 def remove(self):
  if self.current()is None:return
  if self.app.editing_base and self.currency['id']in self.app.base_selection:
   choice=self.app.base_selection[self.currency['id']];key=coin_data.key(self.current())
   if 'coins'in choice:choice['coins']=[k for k in choice['coins']if k!=key]
  del self.currency['coins'][self.index];self.index=None;self.refresh();self.show(0 if self.currency['coins']else None);self.app.refresh_list()

 def changed(self,*_):
  if self.loading:return
  coin=self.current()
  if coin is not None:
   try:previous=coin_data.key(coin)
   except Exception:previous=self.selection_keys.get(id(coin))
   if previous:self.selection_keys[id(coin)]=previous
   coin.update(value=self.value.get(),shape=self.shape_labels.get(self.shape.get(),coin['shape']),**{p:v.get()for p,v in self.paths.items()})
   if self.app.editing_base and self.currency['id']in self.app.base_selection:
    choice=self.app.base_selection[self.currency['id']]
    try:current=coin_data.key(coin)
    except Exception:current=None
    if previous and current and 'coins'in choice:choice['coins']=[current if k==previous else k for k in choice['coins']]
    if current:self.selection_keys[id(coin)]=current
   if self.list.exists(str(self.index)):self.list.item(str(self.index),values=(coin['value'],))
  self.draw()

 def choose(self,part):
  if self.current()is None:return
  path=filedialog.askopenfilename(parent=self.app,title='Choose coin '+part+' image',filetypes=[('Images','*.png *.jpg *.jpeg *.webp *.tif *.tiff *.bmp')])
  if path:coins.image(path,2048 if part=='rim'else 1024);self.paths[part].set(path)

 def height_changed(self,*_):
  if self.loading or self.current()is None:return
  import coin_relief
  coin=self.current();s=coin_relief.settings(coin)
  for p,v in self.height_paths.items():s['height_'+p]=v.get()
  s['mode']='faces'if any(self.height_paths[p].get()for p in self.height_paths)else'flat'
  coin['relief']=s;self.draw()

 def choose_height(self,part):
  if self.current()is None:return
  path=filedialog.askopenfilename(parent=self.app,title='Choose grayscale height '+part,filetypes=[('Height images','*.png *.tif *.tiff *.bmp *.jpg *.jpeg *.webp')])
  if path:
   import coin_relief
   coin_relief.load_face(path);self.height_paths[part].set(path)

 def generate_heights(self):
  if self.current()is None:return
  from coin_relief_ui import estimate_faces
  self.current()['relief']=estimate_faces(self.current(),self.app._workspace());self.show(self.index)
  self.app.status.set('Height Front / Back generated from pictures. Review them; reflections can become false relief.')

 def draw(self):
  shape=self.shape_labels.get(self.shape.get())
  if not shape:return
  folder=coins.template(shape)
  with Image.open(folder/'front-mask.png')as m:
   mask=m.convert('L').resize((90,90),Image.Resampling.LANCZOS);pic=Image.new('RGBA',(90,90),(166,177,185));pic.putalpha(mask)
  self.photos['shape']=ImageTk.PhotoImage(pic,master=self.app);self.shape_preview.configure(image=self.photos['shape'])
  coin=self.current();self.preview_images={}
  for part,label in self.labels.items():
   im=None
   if coin and coin.get(part):
    try:im=coins.preview(coin,part)
    except Exception as e:self.hint.set(str(e))
   if im is None:
    file='atlas-rim-mask.png'if part=='rim'else part+'-guide.png'
    with Image.open(folder/file)as guide:im=guide.convert('RGBA')
   self.preview_images[part]=im
   thumb=ImageOps.contain(im,(220,180)if part!='rim'else(240,150),Image.Resampling.LANCZOS)
   self.photos[part]=ImageTk.PhotoImage(thumb,master=self.app);label.configure(image=self.photos[part],cursor='hand2')
  if not coin:self.hint.set('Select a currency, then add a coin artwork draft.')
  else:self.hint.set('Artwork is saved with your project. Build includes coins, native piles and rolls.')
  import coin_relief
  settings=coin_relief.settings(coin or{})
  for part,label in self.height_labels.items():
   path=settings['height_'+part]
   if path:
    try:
     im=coin_relief.load_face(path).convert('RGBA')
     with Image.open(folder/(part+'-mask.png'))as mask:im.putalpha(mask.convert('L'))
     self.preview_images['height_'+part]=im;thumb=ImageOps.contain(im,(160,120));self.photos['height_'+part]=ImageTk.PhotoImage(thumb,master=self.app);label.configure(image=self.photos['height_'+part],text='',cursor='hand2')
    except Exception as e:label.configure(image='',text=str(e))
   else:label.configure(image='',text='Existing relief is kept'if settings['mode']not in('faces','flat')else'No height image — this side is flat',cursor='')
  self.relief_status.set(coin_relief.MODES[settings['mode']])
  self.roll_wrappers.draw()

 def relief(self):
  if self.current()is not None:
   from coin_relief_ui import ReliefEditor
   return ReliefEditor(self)

 def open_preview(self,part):
  if part not in self.preview_images:return
  self.app.artwork_viewer(self.preview_images[part],'Coin '+part,save_name='Coin-'+part+'.png')

 def examples(self):
  shape=self.shape_labels[self.shape.get()]
  CoinExamples(self.app,shape)

 def export(self):
  coin=self.current()
  if not coin:return
  coins.value(coin.get('value',''))
  for p in ['front','back']:
   if not coin.get(p):raise coins.DataError('Choose both Front and Back coin images before exporting.')
  name=(self.currency.get('code','Coin')+'-'+coin['value']+'-artwork.png').replace('/','_').replace('\\','_')
  path=filedialog.asksaveasfilename(parent=self.app,title='Export coin artwork atlas',defaultextension='.png',initialfile=name,filetypes=[('PNG image','*.png')])
  if path:coins.compose(coin,path);self.app.status.set('Coin artwork atlas saved: '+str(path))

class CoinExamples:
 def __init__(self,app,shape):
  import tkinter as tk
  self.app=app;self.shape=shape;self.window=tk.Toplevel(app);self.window.title('Coin templates · '+coins.catalogue()[shape]['title']);self.window.transient(app)
  body=ttk.Frame(self.window,padding=18);body.pack(fill='both',expand=True)
  ttk.Label(body,text='Choose a template to inspect, zoom or save at its original resolution.',wraplength=540).pack(anchor='w',pady=(0,10))
  self.kind=StringVar(master=self.window,value=next(iter(coins.EXAMPLES)))
  picker=ttk.Combobox(body,textvariable=self.kind,values=list(coins.EXAMPLES),state='readonly',width=53);picker.pack(fill='x')
  self.preview=ttk.Label(body,anchor='center',background='#e0e9ed',cursor='hand2');self.preview.pack(fill='both',expand=True,pady=12)
  self.size=StringVar(master=self.window);ttk.Label(body,textvariable=self.size,style='Muted.TLabel').pack(anchor='w')
  row=ttk.Frame(body);row.pack(fill='x',pady=(12,0));ttk.Button(row,text='Open with zoom…',command=self.zoom).pack(side='left')
  ttk.Button(row,text='Save PNG…',command=lambda:app.guarded(self.save)).pack(side='left',padx=8);ttk.Button(row,text='Close',command=self.window.destroy).pack(side='right')
  picker.bind('<<ComboboxSelected>>',self.draw);self.preview.bind('<Button-1>',lambda e:self.zoom());self.draw()

 def draw(self,event=None):
  self.source=coins.template(self.shape)/coins.EXAMPLES[self.kind.get()]
  with Image.open(self.source)as im:self.image=im.convert('RGBA')
  thumb=ImageOps.contain(self.image,(500,430),Image.Resampling.LANCZOS);self.photo=ImageTk.PhotoImage(thumb,master=self.window);self.preview.configure(image=self.photo)
  self.size.set(f'{self.image.width} × {self.image.height} px · Teal: front · Gold: back · Purple: rim')

 def zoom(self):self.app.artwork_viewer(self.image,self.kind.get(),save_name=self.shape+'-'+self.source.name)

 def save(self,path=None):
  path=path or filedialog.asksaveasfilename(parent=self.window,title='Save original coin template',initialfile=self.shape+'-'+self.source.name,defaultextension='.png',filetypes=[('PNG image','*.png')])
  if path:
   import shutil
   shutil.copy2(self.source,path);self.app.status.set('Original coin template saved: '+str(path))
