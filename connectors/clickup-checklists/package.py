"""Generate the same source ZIP on all platforms. Never include local config or credentials."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo

root = Path(__file__).resolve().parent
with ZipFile(root.parent / "clickup-checklists.zip", "w") as archive:
    for name in ("README.md", "SETUP.md", "checklists.py", "tools.json",
                 "install.py", "test_checklists.py"):
        info = ZipInfo("clickup-checklists/" + name)
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        archive.writestr(info, (root / name).read_bytes().replace(b"\r\n", b"\n"))
