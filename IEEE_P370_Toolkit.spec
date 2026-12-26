# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

block_cipher = None
base_dir = Path('.').resolve()

datas = [
    (str(base_dir / 'modules'), 'modules'),
    (str(base_dir / 'IEEEP370-Matlab-Example'), 'IEEEP370-Matlab-Example'),
]

hiddenimports = [
    'PySide6.QtWebEngineWidgets',
    'PySide6.QtWebEngineCore',
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'skrf',
    'skrf.vectorFitting',
    'plotly',
    'scipy',
    'scipy.interpolate',
    'scipy.signal',
    'scipy.io',
    'numpy',
    'yaml',
    'modules.ieee_p370_modified_time_gate',
    'modules.ieee_p370_modified_time_gate.algorithm',
    'modules.s_parameter_deembedding',
    'modules.s_parameter_deembedding.algorithm',
]

excludes = [
    'PySide6.Qt3DCore',
    'PySide6.Qt3DRender',
    'PySide6.Qt3DAnimation',
    'PySide6.QtQml',
    'PySide6.QtQuick',
    'PySide6.QtQuickWidgets',
    'PySide6.QtBluetooth',
    'PySide6.QtSensors',
    'PySide6.QtPositioning',
    'PySide6.QtNfc',
]

a = Analysis(
    ['desktop/main.py'],
    pathex=[str(base_dir)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='IEEE_P370_Toolkit',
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
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='IEEE_P370_Toolkit_v5',
)
