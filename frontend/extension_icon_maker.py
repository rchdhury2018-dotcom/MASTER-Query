# Returns a hicon from extension and returns a hicon converted into an image 

import win32gui
import win32con
from win32com.shell import shell, shellcon
from PIL import Image
import win32ui
def get_extension_icon(ext, large=True):
    flags = shellcon.SHGFI_ICON | shellcon.SHGFI_USEFILEATTRIBUTES

    if large:
        flags |= shellcon.SHGFI_LARGEICON
    else:
        flags |= shellcon.SHGFI_SMALLICON

    success, info = shell.SHGetFileInfo(
        ext,
        win32con.FILE_ATTRIBUTE_NORMAL,
        flags
    )

    if not success:
        return None

    hicon = info[0]
    return hicon

def hicon_to_image(hicon, size=64):
    hdc = win32ui.CreateDCFromHandle(win32gui.GetDC(0))
    memdc = hdc.CreateCompatibleDC()

    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(hdc, size, size)
    memdc.SelectObject(bmp)

    # draw icon into bitmap
    win32gui.DrawIconEx(
        memdc.GetSafeHdc(),
        0, 0,
        hicon,
        size, size,
        0, None,
        win32con.DI_NORMAL
    )

    bmp_info = bmp.GetInfo()
    bmp_str = bmp.GetBitmapBits(True)

    img = Image.frombuffer(
        'RGB',
        (bmp_info['bmWidth'], bmp_info['bmHeight']),
        bmp_str, 'raw', 'BGRX', 0, 1
    )

    win32gui.DestroyIcon(hicon)
    return img