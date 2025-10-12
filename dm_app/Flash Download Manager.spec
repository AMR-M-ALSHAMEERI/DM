# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['c:\\Users\\LaptopLoanProgramme3\\Desktop\\DM\\dm_app\\gui.py'],
    pathex=[],
    binaries=[],
    datas=[('dm_app/logo.png', '.'), ('dm_app/logo.ico', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Flash Download Manager',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['dm_app\\logo.ico'],
)
