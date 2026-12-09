"""Capture only the test Tk client, including when another app covers it."""
import ctypes
from ctypes import wintypes as W
from PIL import Image

def capture(window,path):
 user=ctypes.WinDLL('user32',use_last_error=True);gdi=ctypes.WinDLL('gdi32',use_last_error=True)
 hwnd=W.HWND(window.winfo_id());rect=W.RECT();assert user.GetClientRect(hwnd,ctypes.byref(rect));w,h=rect.right,rect.bottom
 user.GetDC.argtypes=[W.HWND];user.GetDC.restype=W.HDC
 gdi.CreateCompatibleDC.argtypes=[W.HDC];gdi.CreateCompatibleDC.restype=W.HDC
 gdi.CreateCompatibleBitmap.argtypes=[W.HDC,ctypes.c_int,ctypes.c_int];gdi.CreateCompatibleBitmap.restype=W.HBITMAP
 gdi.SelectObject.argtypes=[W.HDC,W.HGDIOBJ];gdi.SelectObject.restype=W.HGDIOBJ
 user.PrintWindow.argtypes=[W.HWND,W.HDC,W.UINT];user.PrintWindow.restype=W.BOOL
 gdi.GetDIBits.argtypes=[W.HDC,W.HBITMAP,W.UINT,W.UINT,ctypes.c_void_p,ctypes.c_void_p,W.UINT]
 gdi.DeleteObject.argtypes=[W.HGDIOBJ];gdi.DeleteDC.argtypes=[W.HDC];user.ReleaseDC.argtypes=[W.HWND,W.HDC]
 class Header(ctypes.Structure):
  _fields_=[('size',W.DWORD),('width',W.LONG),('height',W.LONG),('planes',W.WORD),('bits',W.WORD),('compression',W.DWORD),('bytes',W.DWORD),('x',W.LONG),('y',W.LONG),('used',W.DWORD),('important',W.DWORD)]
 dc=user.GetDC(hwnd);mem=gdi.CreateCompatibleDC(dc);bitmap=gdi.CreateCompatibleBitmap(dc,w,h);old=gdi.SelectObject(mem,bitmap)
 try:
  assert user.PrintWindow(hwnd,mem,3),'PrintWindow failed'
  header=Header(ctypes.sizeof(Header),w,-h,1,32,0,w*h*4,0,0,0,0);pixels=ctypes.create_string_buffer(w*h*4)
  assert gdi.GetDIBits(mem,bitmap,0,h,pixels,ctypes.byref(header),0)==h
  image=Image.frombytes('RGB',(w,h),pixels.raw,'raw','BGRX');assert len(set(image.resize((64,64)).getdata()))>8,'Blank test window capture';image.save(path)
 finally:
  gdi.SelectObject(mem,old);gdi.DeleteObject(bitmap);gdi.DeleteDC(mem);user.ReleaseDC(hwnd,dc)
