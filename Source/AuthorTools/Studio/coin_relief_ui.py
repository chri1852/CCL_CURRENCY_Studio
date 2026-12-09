"""Simple grayscale face-height controls; atlas/normal work stays in the builder."""
import copy,hashlib,json
from pathlib import Path
from tkinter import ttk,StringVar,BooleanVar,filedialog
from PIL import Image,ImageTk,ImageOps
import coin_relief as relief
import coin_artwork as art

def face_preview(coin,atlas,side):
 canvas=Image.new('RGBA',(1024,1024))
 mapping=json.loads((art.template(coin['shape'])/'mapping.json').read_text())
 for tri in mapping['triangles']:
  if tri['part']==side:art.warp_triangle(canvas,atlas.convert('RGBA'),tri['artwork_px'],[(u*atlas.width,v*atlas.height)for u,v in tri['uv']])
 return canvas

def estimate_faces(coin,folder):
 for side in ['front','back']:
  if not coin.get(side):raise relief.DataError('Choose Front and Back coin pictures first.')
 folder=Path(folder)/'CoinHeightEstimates';folder.mkdir(parents=True,exist_ok=True)
 s=relief.settings(coin);s['mode']='faces';s['height_map']='';s['normal_map']=''
 for side in ['front','back']:
  im=relief.estimate(art.image(coin[side],1024),s['smooth'],1,False)
  path=folder/(hashlib.sha256(im.tobytes()).hexdigest()[:20]+'-'+side+'.png');im.save(path);s['height_'+side]=str(path)
 return s

class ReliefEditor:
 def __init__(self,editor):
  import tkinter as tk
  self.editor=editor;self.app=editor.app;self.coin=editor.current();self.draft=copy.deepcopy(self.coin);self.images={};self.photos={}
  self.window=tk.Toplevel(self.app);self.window.title('Coin relief');self.window.transient(self.app);self.window.geometry('780x640');self.window.minsize(720,600)
  body=ttk.Frame(self.window,padding=18);body.pack(fill='both',expand=True)
  ttk.Label(body,text='Coin relief',style='Heading.TLabel').pack(anchor='w')
  ttk.Label(body,text='Add optional grayscale Height Front / Height Back images under the coin pictures. Light areas stand out; dark areas are recessed. A side without a height image stays flat.',style='Muted.TLabel',wraplength=730).pack(anchor='w',pady=(8,14))
  s=relief.settings(self.coin);self.strength=StringVar(master=self.window,value=str(s['strength']));self.smooth=StringVar(master=self.window,value=str(s['smooth']));self.invert=BooleanVar(master=self.window,value=s['invert'])
  controls=ttk.Frame(body);controls.pack(fill='x')
  for col,(title,var,hi,step)in enumerate([('Relief strength',self.strength,16,.25),('Smoothing',self.smooth,8,.25)]):
   box=ttk.Frame(controls);box.grid(row=0,column=col,padx=(0,24),sticky='w');ttk.Label(box,text=title).pack(anchor='w');ttk.Spinbox(box,textvariable=var,from_=0,to=hi,increment=step,width=11).pack(anchor='w',pady=5)
  ttk.Checkbutton(controls,text='Light areas are recessed',variable=self.invert).grid(row=0,column=2,sticky='w')
  row=ttk.Frame(body);row.pack(fill='x',pady=12)
  ttk.Button(row,text='Preview relief',command=lambda:self.app.guarded(self.generate)).pack(side='left')
  ttk.Label(body,text='Estimation is approximate: reflections and coloured areas can become false relief. Your own grayscale height pictures give more control.',wraplength=730,style='Muted.TLabel').pack(anchor='w')
  panel=ttk.Frame(body);panel.pack(fill='both',expand=True,pady=12);self.labels={}
  for col,side in enumerate(['front','back']):
   panel.columnconfigure(col,weight=1);box=ttk.LabelFrame(panel,text=side.title()+' relief preview',padding=8);box.grid(row=0,column=col,sticky='nsew',padx=(0,8)if col==0 else 0)
   label=ttk.Label(box,anchor='center',background='#e0e9ed',cursor='hand2');label.pack(fill='both',expand=True);label.bind('<Button-1>',lambda e,p=side:self.open(p));self.labels[side]=label
  panel.rowconfigure(0,weight=1)
  self.status=StringVar(master=self.window,value='The program builds the required game maps automatically.');ttk.Label(body,textvariable=self.status,style='Muted.TLabel',wraplength=730).pack(anchor='w')
  row=ttk.Frame(body);row.pack(fill='x',pady=(12,0));ttk.Button(row,text='Cancel',command=self.window.destroy).pack(side='right');ttk.Button(row,text='Apply',command=lambda:self.app.guarded(self.apply)).pack(side='right',padx=8)

 def read(self):
  s=relief.settings(self.draft);s.update(strength=self.strength.get(),smooth=self.smooth.get(),invert=self.invert.get());self.draft['relief']=s
  self.draft['relief']=relief.validate(self.draft);return self.draft['relief']

 def generate(self):
  self.read();self.status.set('Preparing relief preview…');self.window.update_idletasks();_,normal=relief.maps(self.draft)
  if normal is None:
   self.status.set('No height images: both sides stay flat.');self.images={}
   for label in self.labels.values():label.configure(image='',text='Flat')
   return
  shaded=relief.shade(normal,size=1024)
  for side,label in self.labels.items():
   im=face_preview(self.draft,shaded,side);self.images[side]=im;self.photos[side]=ImageTk.PhotoImage(ImageOps.contain(im,(270,270)),master=self.window);label.configure(image=self.photos[side],text='')
  self.status.set('Illustrative lighting preview. Build applies relief to coins, piles and roll ends.')

 def estimate(self):
  self.read();self.draft['relief']=estimate_faces(self.draft,self.app._workspace());self.generate()

 def open(self,side):
  if side in self.images:self.app.artwork_viewer(self.images[side],side.title()+' relief preview',save_name='Coin-'+side+'-relief.png')

 def apply(self):
  self.coin['relief']=self.read();self.editor.show(self.editor.index);self.window.destroy()
