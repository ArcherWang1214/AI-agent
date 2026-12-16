import ctypes as c
from ctypes import wintypes as w
class Blob(c.Structure):
    _fields_=[("size",w.DWORD),("data",c.c_void_p)]
def protect(data, decrypt=False):
    buf=c.create_string_buffer(data)
    payload=Blob(len(data),c.cast(buf,c.c_void_p))
    out=Blob()
    api=c.windll.crypt32.CryptUnprotectData if decrypt else c.windll.crypt32.CryptProtectData
    if not api(c.byref(payload),None,None,None,None,1,c.byref(out)):
        raise c.WinError()
    try: return c.string_at(out.data,out.size)
    finally: c.windll.kernel32.LocalFree(c.c_void_p(out.data))
