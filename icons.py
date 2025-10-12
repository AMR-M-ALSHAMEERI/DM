"""
Icon management module for the File & YouTube Downloader application
Provides colorful, intuitive icons for better visual recognition
"""

import tkinter as tk
import base64
from io import BytesIO
from PIL import Image, ImageTk

# Cache for already loaded icons
_icon_cache = {}

# Base64 encoded icons - more colorful versions
ICON_DATA = {
    "app_icon": """
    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
    Tw8YHbySAAAAAElFTkSuQmCC
    """,
    "download": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABWUlEQVR4nKWSv0sCYRzGP++dQkOD
    g0OLm4uDtDg7tLg5OAn+A7q4ODjUn+BgkEMQRBQhOBd0g4MLDg5BuDg4tDg0GJGgUHefd28N4Z3n
    nfR9tue5z/fzeZ/nEZTYeDwe+jyvCowABbClquuqqqr1eh3P8wAeoyh6At6B7+12G5dJxDKO4yEg
    McYEQogx3/enrbUrruvOOY4zfFJuMsYcAGvlCJFzzrXWYq3FWkscx2RZ9hVF0a3v+wCfwMYgwImI
    eJ7njI+Nno6OjZ1PTk5PVNWUEU9z/0AaY6pBEExMTtQuvM3NRdM0bpSr/SvA0El5d7vXC9I0TYj5
    0W8GPwDdSm0J2PvngmKpQdEGncskSXDOtYwxF0qpBnAHLBw6GzRN86lUAdhX1TqwCnSy7EWlage4
    7XQ6nV63e5+m6WsYhh9hGL4Umxh0C8VfRrHfwRhjlVKRUurzF8QfbkNT7rmcSEwAAAAASUVORK5C
    YII=
    """,
    "file": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACK0lEQVR4nGWTTUhUURTHf/e+82Y+
    dTRlpqgUozIIrIjaCIW0CheBLcJWQS2iRbQpEFy0DNq4CVoEtQgkAhGhpkWLaGE2VhT5MZZfOeX3
    fL6Z9+7rvsY0J+7m3nP/5/zPuecqERHKzMu35xx0Ntm2bTiqKEoxiiDFKGnP9v37sgVRVc3OWFx+
    8PTjF2PMcQCr5I7mHMvw5CFxNB5EJPCcbvR83rTl7CF27iml1B9ZEBFUVRt90eSRJoJBh86LN+j9
    9oneH71cPnOOP6H1CUQEpRRKKUSE1i3riVpRrl++wsed+8ivHT183rrxWzQIYIlgWYr5udlkcnPw
    BnK0Ntdxf6qJgeQQH4YGeDF58zSAKQBErAgA3Z8GcBwbFPiuy8P+txw9cKmYUIEUACxVZMhkMqSn
    p1GWwrJtLMvCsi1QiqxnJsoBigCWpZifm+XG/buICJZtY1k2lm1hWRbGGMbc96sCVMwgm83iOA6u
    6+J5Hr7v4/s+vu9jjEEKkVUFimuglEIpRSQSwXEcHMfBdV0cx8FxHGzbJplMks/niwAFsKIGRQSl
    QDSKZVmkUimMMZz83ca7oc8Mt3Vw69oA09PTAJw6d3nlGhQNJpvNLgXUajQWi/HlUz+NSoLVBr+z
    RhgfH2fduvUAJBIJotFowYkiQCwWw/d9jDGEYcjExAQTExMMDg7S0dGBMYYwDEkkEkUlrXQBYbvd
    7rJtOwWoMAx9EdH5fD4bhqGXzWYDY0zOGOMVjLtcgDHG/wZWaWu4nsNDmwAAAABJRU5ErkJggg==
    """,
    "folder": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABXklEQVR4nKWTsUtCURjFf+/lpBDR
    YtFWQxTh4FJQNDgFQUtb0N9QNDg11FpT0dQfUFtQEEFDW2ub1FYRlEYgOKTgoL5Bff1eQ7yX+FLQ
    Cwcu997zO+d859yrAMbjscr/QgEolUpzNZfLBZfLxWw2Yzab4XA4sNvtaJpGp9Ph5cMB8JKJf2Aa
    c9xuN+l0GsuycLlc6LqO3+8nHo/zUa8TvB2SAj6BGmCZ2TAMcrkcgUCAVCoFQKVSwev1Eo1G2d/c
    Yy+xBVACriYAcSEEwWCQcDhMPB5HKYVSComDw+1sEHYpTBExkbJarRKJRHC73QB4PB7a7TYPb6+c
    n8L83ARACCG/ASKRCMPhkFarRbPZpFwuI6XE6/VitV7jUSeS9bLUMQA4kFLqoVCIXq+HlJLBYEC/
    32cwGHBVr2C8GOsixnkQ6HMdJ1fpqT5aWICVyQhGoxG6rtPtdmm329RqNXQ0EjuJpeC5+AVHGmpl
    /ETLPwAAAABJRU5ErkJggg==
    """,
    "youtube": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABuElEQVR4nLWTy2sTURSHv5lMk5hJ
    U9OXbYypFCz1AYquXAn+AwXdCi7diC7VlRsR8bFx4UJwI8WFiAvdFhQEFVQELbQNpRRiKk1rM5lM
    ZiaZe48LkzQPF/7gc+/vwjnfPVzuMYio5/HRyecU2gPylknUsrhc8im0LRnrKtPr3hWTuvcKYhJA
    StBCoJVCSIkUmkLb4mQpZLRrUfJNjt3b0DsA0BrCEJQCIQAFoe6a37PB/MDF9w1mbH8IUM/j8lN/
    Yo0N3FppEEpN0nLX4sPCxkcJIANvKfU5GO7RKj5RLsPgYTj7dDEBhP/gdk5waVvG5LHLYU2vty/M
    XL393TFMMcU9tg3bszB/BT7dgyd7YaEIC1eg8uvvwYao5zEfiJiJpePBiZuwaw6OXoPsXsi48G4G
    3l7/Z6C1ojvfIChsgMRLfpn9MJ6H7dtgohvG+uBnFX7XXjAA2iAIaFRW4OiMeQyTR9r1cB2ca0HQ
    Aa4D0oBcE3Z24GRh1wIUbgPfotXBzsExwXGg4xTmURjPQ6vZnrxzBvZF+1NUvLYhomWRD3zW7Qw3
    kyGfy9JRE9HWIU1SPaJa11xb9JYCgD9jgRP4s/xpXwAAAABJRU5ErkJggg==
    """,
    "quality": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACNklEQVR4nIWTz0tUURTHP/e++2Y0
    x8nxDdofVAvBoIVtIhe1qE1QtHJRqxYtaiFE/0UQRLWsbUHbWhQUQbSQ0ESzJrU0xX5MzvP9mHfv
    PS3GGS1J+sLhcM/hfM/3nHPvFURkvXj6/OB3FLpqaCZqk1gjtTQJlVhGtTRSRFpZb6KirZGViKgx
    xiAiKKVQShGGIUIItNZYa4njGGMMURQhhDg2d1X7AeY/fCmtnDyWn5/b+GiMiXGyLn6+gF/IgxC8
    /TZG5eKZBJoAiOs3Lk1qrfcGfp61pg3VagXnHE456vUawghmXy0lzM4LOzDG4pzDOce78aQHayDw
    PHzP47/tcCD+ciV58HnK1GpVnLM45/hZ+kG5XMY5S6NRx9oG9foacRwTRSFRGDa3dZTztG3f5PxC
    IKLEWoPWmjgKmZ56QxAESCHQOsZoTbVSRmuN5/tJj9YlgDwA0dRUQxzHxGGIMYa56Xf4foC1lqVS
    iTCMCMMQrTVBoOjq7kYplaxgZm4OLwk9eXv31sJ2ESZGXxD4AWEYEkURvu8nPcYYlNdDz94+sllF
    dnz8aUYppfL5PNlcjt9LS+zo3E1pdo65mXcJpLVGKUUURSilUEpRqVTwlWLf/gMHw8bK+s+S4ZFj
    7O8f4PHwJfbt20v39FTyhYQQWGuTJ4RAKUUul8v09OzvPn3q+A5skvj+48fvVCrV3Oh3Ukrx6Ppl
    UnaOB7fuJhs45+jo6LgahiHGmMazZ88BvrUB6vW6yGazrbLMZrNJnZRyE3n1H/b4AcP1JkZdj2yJ
    AAAAAElFTkSuQmCC
    """,
    "pause": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABU0lEQVR4nKWSzytFQRTHP3Pnvsvb
    8D5Jdsr7A5JYWCj5A1hYWFgpJf+ApYWFpWJjwcZfYCGUlY2SbEjZscSCyE/53Z25FvfeuFe88s2Z
    mTNzvud8zx0lIuxsbxlVXS1p1G4Gu9vbCVKqteqCMaZXRKS7p5f6+obYpjlzxs31Jc65c1U1tWta
    KbUkCIJpEfENIQMPmYhM5e/uywpnAr/z/AkiQhQZwjAkMgZrLZ7nIc6htZK0D356KCLEWkKlUgxO
    QUqRDICSUgqtE5xWGnHGuRQhxlmLcxbnLCICCNYYjLVprrBGUCq9RBSRSNe1wlpLFEWJeecQY4gj
    g3MOmyLU4fseSc//BVgHr+Xfpc85R7lUxBMRjFas53O/9iSSREjb/UnidDjd2a0UJ2enlItFtNa8
    vr3zdH+LUir7RiAT0bFRGh/yBw/GmD3gRZVKpSJwBOT+4fkDrUF3kPzF5GkAAAAASUVORK5CYII=
    """,
    "play": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABK0lEQVR4nKWTvUoDURCFv7l7vRAQ
    V0XQJo0W/lRWsRKxsBVE8BlsfAcbKwvfwDfQwkbERtBCRYJCsNssRJLdu5vNOrNjsZv1RwRPNwwz
    Z84ZzoyiqnzqYPJYRJZE5EREuuLjrUHgbS2X64jI1vTsXG12rlpwSZJ8+06pVM4DSfxK4/H2+oqq
    toHlXGCwADC/sIiq5pgztL6yAJyKyD6AmHkxeXl+IooipBgn7t2w3+vhfcIgbIPBrJczb4xhfmGR
    MAx5vL/l5f0j+9cZhgQbBPT7fdJeF5wxGO+JExgMh+AdKhJM4xnTWwMQRVVqC3XaFxf0er10diLJ
    JNUYg3MOaw3FwPLa3eaAHXVOkbcbK9XqStcVbbN9jlQqUiwU8N7TvL4pq+pZFv9f+gIic3IYPbAj
    YgAAAABJRU5ErkJggg==
    """,
    "cancel": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABpUlEQVR4nJ2Tv2pUURDGf3PPubvJ
    2mgkNiYWFsEg+AIpJI0W+g4KFoKVnWBhZZ3KBxBbGystFETBB1jQgEXiGtiw2ex6/5y5MxZ3I8Hs
    RvLBwDAw853vzBnYZ34+PnALYA/QqN0j6Sr6PQeArtfVVuUkLa1qTZLaEl9LWlO1RcfpdY8JndZ5
    kqS1f5nWJb0az/6KbVYJIVAsZMQ7d5JnL55GYLAncZYkxBiZZzIcjzj95Mkdk+dlyftvX5FCzLKM
    YpxGy+Eg/3C0iM8CWZYBbMcQt4wxkiY5WZ53zj1+cP/kkQUwM8g3EXeX3H0n0QUws52Eu+PuFEVB
    URQAvX0AAHfHzFhZXt73reTubLdb7TVZllGWJarKqz+fmVZVTZJgZgf61ECq6znT6RQzI4aAlBJJ
    kpx+fDs4tlSsviJ9nFYhpYQZhBgOACBmnVkpRbO1XgdVpX1UoHt9hTRfOj6b5D3VohdCaKhJjYY7
    peR5XjdT1WpR1PKJpc5kMntRXxg0TFXJut0u65ubg5sXLt0puqvvf3xr3uyd/334p2fmPyBWfmpW
    6Y7tAAAAAElFTkSuQmCC
    """,
    "close": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACKklEQVR4nGNgGDTg4sWLzqdOnUrB
    pcbQwNDwf0HcQlxqGBkZGRmvXLliy/j/P+N/BgYGRgYGBsZ/f/8xvX//nunHz1/sH56/CxJiYuP7
    9+8/+//fDGx/mP4xMjIwMPxjZPz//z/jXwbG/x8/fVb99fuvhLCo+H9FJcX/TMzM/9lZWf+zszIz
    MDMzMzAyMDAwhH+JRjJAjHtJNgiLi/9nYmL+z8rEAt6MDhYGBgZDeD2cRrExMv7//+8fw/9/f/9+
    +/r90eTpaV7///8/C2fb7h5+4QD0sF908PZ/7DKf5BsXsUYzMDK8eLRt/pTFy/b9zw9p2inIuypZ
    Su3GGQZGRgaGMwzZmpZiQesWrfzqkNK+kC+h93fDwo0MDAwMdsy1Ye+YGRkYGTWKTgr/f8v4hIGB
    geH03ZPOfMIvVx/4tJ6B4f+xBQwMDApFJ4ftu/mImYGB4YW9VfdyZJdl/CpX9YUzMzP/nz1vw38G
    BoZXDAwMF4EOuPX481mZaKf6MwwMDPdeYVf4//+/IBMTEwMTI9P/GdOm/0d3AQMDAwPDO9FHDDMr
    V/z/9vvbtqiA8J3SopL/30nmfUey6MXJJy+yi05KvHJTwFHsysm/fxiYmI/+/vn7XYpD4n8WJobf
    vz//vPTo1cuXZ3+cZXjH8O7/GPYx4F3fXHbzxbNPpb9//Lm1cs4qVh4entv8QgIrJMXFFog1SQgJ
    MFRkvFv2+scMEwYGBoZFiYuY45nj/wMAaU2G3ZXf7QQAAAAASUVORK5CYII=
    """,
    "success": """
    iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAD/0lEQVR4nMWXX2xTdRTHv+fe29u1
    g2474DAZIASdQ9DFNEHGZBM1ioFo8GVGnzQxPKnxSYnGxMSYGP8kJCZq4pMPYgyiJAZJ1FeiiRJ8
    2CQSEhOCW8ua21rWP+u9x4fedle61m0kfpObNDfn/M7n/H7n9/vdK5gFd33vexuY8QoJaRNC7HAc
    p00ptZaEQASVKzDnCcGQTqdPBVX1aDwe/6bb7/9tduxyeALbd3q9W5n5TQA7AWi/3QZXqXaJyKsB
    gBIp2XvlALp9vl6l1AcAdpVuRfR/IwDQiwDATOfn/QJ7/f4IEX1KRC9MkRe5nsKeZNGzpGZ5naII
    YH5KClw1AJvtqTboBIBN9gRzGZmlkvSTIurOAATQX5HHXEBghJn7PKq6vdvv751uIwBsmvpK1sL9
    Z09jzcN7wMy4OXITV/71ww6bkglT1W8CgN6dO0pCSJuZeb1SaiPAXgAbt2/+YKalwMbWblsXQRAT
    cbElK5whwDfJHYeTZrw2Y2hdAKxzuRTGpi5ueSM/Po7kHRNawECgzkAgXAetzkDgtRrpZiiCrNl0
    gcs8FQF6dGFprWA0b1C4dhXkDZIQyCRujV3EAaNjNwAsGCMdGMxzNw3QdwXecBQ0OSMH76iIpRNa
    A8bPXPATwPIOQLP0BtvMJ9Rh5hynTA9Oy9gN9R9b+LF8So53nCoI0CBDrZWbuyMrgLJAI2SjIORU
    VQK4Fiw2w9H4bmGAkDUiIkTErCsKPJoAlpEarSDZaOfXL12oH0CkEl2t0CpQhHmxNwUYZAvXk7fY
    exEIVWFAVxUkMYlk5xnk6r2DrEEra8ZJ0uAPhkDN1c+A0KnM4Bg/9J3DGVTZ3lVOOx7dujDGzVwZ
    QGRKbbiqwPYpQ4lyyFW5a1n3CO8tAFWV2A4VQp7mzCeRw2vF89Apbcy0PSn/jWY+mFQdoJkKrOZr
    yxqFZBNgZMNx9A47Cqgw49K8OviYEepeR5IBUwDjgkpzpwnVcMdeKXkG3vMUQGgKAlsKItwA5Z7O
    coWXywEElnFvJDjwyhV+JgDd7lyaMk0hlwdyD0skgZgBEXJDNd3zPGcDyGcHnDrH3Hk6MwBTxjvI
    s1HwBKYlQgikYrcw+vOFQjAGbvCZY3OXLgCw+OHHr+RS8UsUWq/X0hOLgEfrQPpEicq537b5xfNI
    /jE8nZuds8YipGaNQkTB4MltofCGU4lrvx/NJG6+SQC6/H6vUuoggN2FUAvGU1Hl0puFQSgoIUXx
    D1iwIW9ly7DDyrrmuQiSEbjpUBBe6eKLRUMrfH3haHhXJDr/e60moAE4du1az7G+vhOHLl78GYDM
    vUNEXcXJGAC63O5QltkXq63dHvB4HnMc5wFmbjYMw63rukgmk0vb2toW7d+/X9m2rUfDoXEA/wCQ
    xfhZ6Q9hD6Qk+LbtFAAAAABJRU5ErkJggg==
    """,
    "no_resume": """
    iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABo0lEQVR4nK2TsW4TQRCG/9mdvbMh
    OCE4OBfBkRAIHkDiCULLK9DyDnRUdPQ09DQpkAAlUiQkpACEcCDk7M6Wu9s9ii3bSRSJhimu2Jn5
    9B//DDnnkAO9fPXizB8hhN4oYzbSsnx89+69NfsiAcCQJPl8bvnhpXY9WwHwOAnwZtGdJw+7GdDo
    jDBKIxllGKUZVFzEnR8zkFdeGGFwi6S0QDcKjQGMRVrY2QiD2wDg7oDaSilRbiEh4kXgjKmB0WjY
    AMA5h7XWb7xYg5rdYm6tsUvA0ncKAHobwNwUu6A2h7U2A3C6sb8ae1cYjYaGiDDTPuDuKQHARWct
    qqqCUgqlVACAEhG0UQR4TETEvRELgHUUQQiBWheAcw7Gz1IKzEDWHeM4hRACWseQEqIojjrTg8E9
    EWcv6jVYTSQnGZSSIALiEZgLHMfjg+PB2UuSEhCCYcySr68+AmBzJ4KQrTbQxFcHfwC0LGN8PhuB
    2S3umRXAWdFfAfRhtuCiqibdtB4wz80s+/20CP/n0Q9PHz0zpaLZ1F6rcRzFnc7FQb/fuXeVs38B
    faWdoxFE1YsAAAAASUVORK5CYII=
    """
}

def get_icon(name, size=None):
    """Get an icon from the cache or load it from the encoded data"""
    cache_key = f"{name}_{size[0]}x{size[1]}" if size else name
    
    if cache_key in _icon_cache:
        return _icon_cache[cache_key]
    
    if name not in ICON_DATA:
        # Return a default blank icon
        img = Image.new('RGBA', size or (16, 16), (0, 0, 0, 0))
        photo = ImageTk.PhotoImage(img)
        _icon_cache[cache_key] = photo
        return photo
    
    # Load icon from base64 data
    icon_data = ICON_DATA[name].strip()
    try:
        img_data = base64.b64decode(icon_data)
        img = Image.open(BytesIO(img_data))
        
        if size:
            img = img.resize(size, Image.LANCZOS if hasattr(Image, 'LANCZOS') else Image.ANTIALIAS)
            
        photo = ImageTk.PhotoImage(img)
        _icon_cache[cache_key] = photo
        return photo
    except Exception as e:
        print(f"Error loading icon {name}: {e}")
        # Return a default blank icon
        img = Image.new('RGBA', size or (16, 16), (0, 0, 0, 0))
        photo = ImageTk.PhotoImage(img)
        _icon_cache[cache_key] = photo
        return photo
