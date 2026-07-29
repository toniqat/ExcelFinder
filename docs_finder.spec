# -*- mode: python ; coding: utf-8 -*-
import shutil
import os
from PyInstaller.utils.hooks import collect_all

block_cipher = None

# 플러그인이 lazy import 하는 외부 패키지 — 서브모듈/데이터 파일까지 번들에 포함
# (docx: python-docx, pptx: python-pptx, pdfminer: pdfminer.six, yaml: PyYAML, olefile: HWP)
_plugin_packages = ['docx', 'pptx', 'pdfminer', 'yaml', 'olefile']
_plugin_datas = []
_plugin_binaries = []
_plugin_hiddenimports = []
for _pkg in _plugin_packages:
    _d, _b, _h = collect_all(_pkg)
    _plugin_datas += _d
    _plugin_binaries += _b
    _plugin_hiddenimports += _h

a = Analysis(
    ['main.py'],
    pathex=['src'],
    binaries=_plugin_binaries,
    # NOTE: config/ 는 번들하지 않는다.
    #   런타임에는 exe 옆의 config/ 를 보고(main_app._get_filter_config_path,
    #   SettingsManager.__init__) 없으면 새로 만든다. _internal/config 는 절대 읽히지
    #   않으면서 개발용 config/cache/ (100MB+)를 통째로 끌고 들어와 배포 용량만 부풀린다.
    datas=_plugin_datas,
    hiddenimports=[
        'pandas',
        'numpy',
        'PyQt5',
        'PyQt5.QtWidgets',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.sip',
        'xlrd',
        'openpyxl',
        'psutil',
        'concurrent.futures',
        'multiprocessing',
        'threading',
        'queue',
        # Explicitly include all src modules
        'config',
        'main_app',
        'loading_dialog',
        'search_worker',
        'search_utils',
        'streaming_search',
        'file_processor',
        'excel_utils',
        'app_settings',
        'file_cache',
        'ui_components',
        'sheet_viewer',
        'search_exception_dialog_improved',
        'constants',
        'result_model',
        'plugin_registry',
        'plugin_base',
    ] + _plugin_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # 이 앱이 쓰지 않는 무거운 의존성 제외 (다른 패키지가 optional import 하는 것들)
    excludes=[
        'tkinter',
        'matplotlib',
        'scipy',
        'IPython',
        'jupyter',
        'notebook',
        'pytest',
        'setuptools',
        'pip',
        'sqlalchemy',
        'bs4',
        'html5lib',
        # PyQt5 중 미사용 모듈
        'PyQt5.QtQml',
        'PyQt5.QtQuick',
        'PyQt5.QtQuickWidgets',
        'PyQt5.QtWebEngine',
        'PyQt5.QtWebEngineWidgets',
        'PyQt5.QtWebSockets',
        'PyQt5.QtMultimedia',
        'PyQt5.QtMultimediaWidgets',
        'PyQt5.QtBluetooth',
        'PyQt5.QtNfc',
        'PyQt5.QtPositioning',
        'PyQt5.QtLocation',
        'PyQt5.QtSensors',
        'PyQt5.QtSerialPort',
        'PyQt5.QtTest',
        'PyQt5.QtOpenGL',
        'PyQt5.QtDesigner',
        'PyQt5.QtHelp',
        'PyQt5.QtSql',
        'PyQt5.QtXml',
        'PyQt5.QtXmlPatterns',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# ---------------------------------------------------------------------------
# Qt 런타임 슬림화
# ---------------------------------------------------------------------------
# PyQt5 훅은 Qt 전체 런타임을 넣는다. 이 앱은 순수 QtWidgets 앱이라 아래 항목은
# 로드되지 않는다. 되돌리려면 해당 항목을 리스트에서 빼면 된다.

# 1) 미사용 Qt DLL
#    - opengl32sw / d3dcompiler_47 / libGLESv2 / libEGL: 소프트웨어 GL + ANGLE 폴백.
#      QtWidgets 렌더링에는 불필요. (GPU 드라이버가 없는 VM/RDP에서 문제가 생기면
#      opengl32sw.dll 을 이 목록에서 제거할 것)
#    - Qt5Quick / Qt5Qml / Qt5QmlModels: QML 스택. 사용 안 함.
#    - Qt5Network: Qt5Qml 이 링크하던 것으로, QML 제거 시 함께 불필요.
#    - Qt5WebSockets / Qt5DBus: 사용 안 함 (DBus 는 Windows 에서 무의미).
_excluded_dlls = {
    'opengl32sw.dll',
    'd3dcompiler_47.dll',
    'libglesv2.dll',
    'libegl.dll',
    'qt5quick.dll',
    'qt5qml.dll',
    'qt5qmlmodels.dll',
    'qt5network.dll',
    'qt5websockets.dll',
    'qt5dbus.dll',
}

# 2) 미사용 Qt 플러그인
#    platforms: qwindows 만 있으면 된다 (qminimal/qoffscreen/qwebgl 은 헤드리스용).
#    imageformats: 아이콘 리소스가 쓰는 ico/png/svg/gif/jpeg 만 유지.
_excluded_qt_plugins = {
    'qminimal.dll',
    'qoffscreen.dll',
    'qwebgl.dll',
    'qwebp.dll',
    'qtiff.dll',
    'qicns.dll',
    'qtga.dll',
    'qwbmp.dll',
}

# 3) Qt 번역 파일: 표준 다이얼로그 문구용. 한국어/영어만 유지하고 나머지 70여 개 제거.
_kept_translations = ('_ko.qm', '_en.qm')


def _keep_binary(entry):
    dest = entry[0].replace('\\', '/')
    name = os.path.basename(dest).lower()
    if name in _excluded_dlls:
        return False
    if 'qt5/plugins/' in dest.lower() and name in _excluded_qt_plugins:
        return False
    return True


def _keep_data(entry):
    dest = entry[0].replace('\\', '/').lower()
    if '/translations/' in dest and dest.endswith('.qm'):
        return dest.endswith(_kept_translations)
    return True


_before = len(a.binaries) + len(a.datas)
a.binaries = TOC([e for e in a.binaries if _keep_binary(e)])
a.datas = TOC([e for e in a.datas if _keep_data(e)])
print(f"[spec] Qt slim: {_before} -> {len(a.binaries) + len(a.datas)} entries")

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='DocsFinder',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon\\icon.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='DocsFinder'
)

# icon, plugins 폴더를 루트에 직접 복사 (_internal 내부에 넣지 않음)
# 앱은 exe 옆(루트)의 icon/, plugins/ 를 찾으므로 반드시 루트에 있어야 한다.
# cwd에 의존하지 않도록 PyInstaller가 제공하는 DISTPATH/SPECPATH 절대경로 사용.
# __pycache__ 등 빌드 부산물은 복사에서 제외한다.
_ignore = shutil.ignore_patterns('__pycache__', '*.pyc', '*.pyo')
_dist_root = os.path.join(DISTPATH, 'DocsFinder')
for _folder in ('icon', 'plugins'):
    _src = os.path.join(SPECPATH, _folder)
    _dst = os.path.join(_dist_root, _folder)
    if os.path.exists(_src):
        if os.path.exists(_dst):
            shutil.rmtree(_dst)
        shutil.copytree(_src, _dst, ignore=_ignore)
        print(f"[spec] copied {_folder} -> {_dst}")
    else:
        print(f"[spec] WARNING: source folder not found: {_src}")
