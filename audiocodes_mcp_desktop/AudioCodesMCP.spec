
# Build on Windows with:
# pyinstaller --clean AudioCodesMCP.spec

from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# Collect only the MCP server components.
# Do not collect mcp.cli because this application does not need it.
hiddenimports = (
    collect_submodules("mcp.server")
    + collect_submodules("mcp.shared")
    + collect_submodules("uvicorn")
    + collect_submodules("keyring.backends")
)

# MCP package data
datas = collect_data_files("mcp")

a = Analysis(
    ["app/main.py"],
    pathex=["."],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "mcp.cli",
        "mcp.cli.cli",
        "typer",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AudioCodesMCP",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="AudioCodesMCP",
)
