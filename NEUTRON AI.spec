# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('config.json', '.'), ('assets', 'assets'), ('database', 'database'), ('data', 'data'), ('skills', 'skills'), ('core', 'core'), ('ABOUT_NEUTRON.md', '.')]
binaries = []
hiddenimports = ['pywhatkit', 'wikipedia', 'pyautogui', 'yaml', 'win32com', 'pywintypes', 'pythoncom', 'numpy']
tmp_ret = collect_all('customtkinter')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('chatterbot')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('spacy')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('en_core_web_sm')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('thinc')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('pydantic')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

# Exclude massive bloat that's unnecessary at runtime
EXCLUDES = [
    'tkinter.test', 'unittest', 'pdb',
    'setuptools', 'pip', 'distutils', 'venv',
    'matplotlib', 'pandas', 'scipy',
    'IPython', 'jupyter', 'notebook',
    'PyQt5', 'PyQt6', 'PySide2', 'PySide6',
    'curses', 'turtle', 'turtledemo',
    'chatterbot_corpus',
    # Exclude ALL spaCy test files and non-English languages (save ~200MB+)
    'spacy.tests',
    'spacy.lang.af', 'spacy.lang.am', 'spacy.lang.ar', 'spacy.lang.az',
    'spacy.lang.bg', 'spacy.lang.bn', 'spacy.lang.bo', 'spacy.lang.ca',
    'spacy.lang.cs', 'spacy.lang.da', 'spacy.lang.de', 'spacy.lang.dsb',
    'spacy.lang.el', 'spacy.lang.es', 'spacy.lang.et', 'spacy.lang.eu',
    'spacy.lang.fa', 'spacy.lang.fi', 'spacy.lang.fo', 'spacy.lang.fr',
    'spacy.lang.ga', 'spacy.lang.gd', 'spacy.lang.grc', 'spacy.lang.gu',
    'spacy.lang.he', 'spacy.lang.hi', 'spacy.lang.hr', 'spacy.lang.hsb',
    'spacy.lang.ht', 'spacy.lang.hu', 'spacy.lang.hy', 'spacy.lang.id',
    'spacy.lang.is', 'spacy.lang.it', 'spacy.lang.ja', 'spacy.lang.kk',
    'spacy.lang.km', 'spacy.lang.kn', 'spacy.lang.ko', 'spacy.lang.ky',
    'spacy.lang.lb', 'spacy.lang.lt', 'spacy.lang.lv', 'spacy.lang.mk',
    'spacy.lang.ml', 'spacy.lang.mr', 'spacy.lang.ms', 'spacy.lang.mt',
    'spacy.lang.mul', 'spacy.lang.nb', 'spacy.lang.ne', 'spacy.lang.nl',
    'spacy.lang.nn', 'spacy.lang.pl', 'spacy.lang.pt', 'spacy.lang.ro',
    'spacy.lang.ru', 'spacy.lang.sa', 'spacy.lang.sk', 'spacy.lang.sl',
    'spacy.lang.sq', 'spacy.lang.sr', 'spacy.lang.sv', 'spacy.lang.ta',
    'spacy.lang.te', 'spacy.lang.th', 'spacy.lang.ti', 'spacy.lang.tl',
    'spacy.lang.tr', 'spacy.lang.tt', 'spacy.lang.uk', 'spacy.lang.ur',
    'spacy.lang.vi', 'spacy.lang.yo', 'spacy.lang.zh',
]

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='NEUTRON AI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['logo.png'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='NEUTRON AI',
)