"""Optional denomination/common roll-paper controls with preview and UV guide."""
from tkinter import ttk,StringVar,filedialog
from PIL import ImageOps,ImageTk
import coin_roll_artwork as art

class RollWrappers:
 def __init__(self,editor,parent):
  self.editor=editor;self.app=editor.app;self.loading=False;self.paths={};self.labels={};self.images={};self.photos={};self.status={}
  box=ttk.LabelFrame(parent,text='Roll wrappers (optional)',padding=10);box.pack(fill='x',pady=(2,12));box.columnconfigure(0,weight=1);box.columnconfigure(1,weight=1)
  for col,(kind,title)in enumerate((('coin','Perfect roll · selected denomination'),('currency','Mixed roll · this currency'))):
   card=ttk.LabelFrame(box,text=title,padding=10);card.grid(row=0,column=col,sticky='nsew',padx=(0,8)if col==0 else(0,0));card.columnconfigure(0,weight=1)
   variable=StringVar(master=self.app);self.paths[kind]=variable
   ttk.Entry(card,textvariable=variable,state='readonly',width=16).grid(row=0,column=0,sticky='ew')
   buttons=ttk.Frame(card);buttons.grid(row=1,column=0,sticky='w',pady=(6,4))
   ttk.Button(buttons,text='Browse…',width=9,command=lambda k=kind:self.app.guarded(lambda:self.choose(k))).pack(side='left')
   ttk.Button(buttons,text='Clear',width=6,command=lambda k=kind:self.paths[k].set('')).pack(side='left',padx=6)
   ttk.Button(buttons,text='Template…',width=10,command=self.template).pack(side='left')
   ttk.Button(card,text='View blank drawing canvas…',command=lambda:self.app.artwork_viewer(art.guide(blank=True),'Blank roll wrapper · 512 × 512',save_name='Roll-wrapper-blank-512.png')).grid(row=5,column=0,sticky='w',pady=(8,0))
   ttk.Label(card,text='512 × 512 px · 1:1 · empty = automatic\nSquare images are resized; transparency becomes white.',style='Muted.TLabel',wraplength=260).grid(row=2,column=0,sticky='w',pady=(2,8))
   label=ttk.Label(card,background='#e0e9ed',anchor='center');label.grid(row=3,column=0,sticky='ew');label.bind('<Button-1>',lambda e,k=kind:self.preview(k));self.labels[kind]=label
   self.status[kind]=StringVar(master=self.app);ttk.Label(card,textvariable=self.status[kind],style='Muted.TLabel',wraplength=250).grid(row=4,column=0,sticky='w',pady=(6,0))
   variable.trace_add('write',lambda *_,k=kind:self.changed(k))
 def owner(self,kind):return self.editor.current()if kind=='coin'else self.editor.currency
 def key(self,kind):return 'roll_image'if kind=='coin'else'coin_roll_image'
 def changed(self,kind):
  if self.loading:return
  owner=self.owner(kind)
  if owner is not None:owner[self.key(kind)]=self.paths[kind].get()
  self.draw()
 def choose(self,kind):
  if self.owner(kind)is None:return
  path=filedialog.askopenfilename(parent=self.app,title='Choose roll wrapper',filetypes=[('Images','*.png *.jpg *.jpeg *.webp *.tif *.tiff *.bmp')])
  if path:art.load(path);self.paths[kind].set(path)
 def draw(self):
  self.loading=True
  try:
   for kind,var in self.paths.items():
    owner=self.owner(kind);path=(owner or{}).get(self.key(kind),'');var.set(path)
    try:
     if path:im=art.load(path);label='Custom wrapper'
     elif owner is not None:
      import coin_assets,coin_data
      value=coin_data.amount(owner)if kind=='coin'else''
      im=coin_assets.markings((self.editor.currency or{}).get('code',''),value);label='Automatic · currency + denomination'if kind=='coin'else'Automatic · currency only'
     else:im=art.guide();label='Select a coin'if kind=='coin'else'Select a currency'
     self.images[kind]=im;thumb=ImageOps.contain(im,(190,190));self.photos[kind]=ImageTk.PhotoImage(thumb,master=self.app)
     self.labels[kind].configure(image=self.photos[kind],cursor='hand2',text='');self.status[kind].set(label)
    except Exception as e:
     self.images.pop(kind,None);self.labels[kind].configure(image='',text='Preview unavailable',cursor='');self.status[kind].set(str(e))
  finally:self.loading=False
 def preview(self,kind):
  if kind in self.images:return self.app.artwork_viewer(self.images[kind],'Roll wrapper',save_name='Roll-wrapper.png')
 def template(self):
  return self.app.artwork_viewer(art.guide(),'Roll wrapper UV guide · 512 × 512',save_name='Roll-wrapper-template-512.png')
