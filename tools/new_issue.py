"""สร้างโฟลเดอร์ issues/<ID>/ จากแม่แบบ แล้วแทน <ID> ให้
ใช้: python -X utf8 tools/new_issue.py <ID> [--type desktop|api ...]      (ไม่ระบุ = desktop)
     หลายประเภท: --type desktop api → issue.robot + issue_api.robot
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

ISSUES = Path(__file__).resolve().parent.parent / "issues"

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("id")
ap.add_argument("--type", nargs="+", choices=["desktop", "api"], default=["desktop"])
a = ap.parse_args()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", a.id):
    sys.exit(f"เลข issue ไม่ถูกรูปแบบ: {a.id}")
dest = ISSUES / a.id
if dest.exists():
    sys.exit(f"มี {dest} อยู่แล้ว — ใช้ของเดิมต่อ (ไม่เขียนทับ)")

shutil.copytree(ISSUES / "_template", dest, ignore=shutil.ignore_patterns("evidence", "__pycache__", "TestResult_*", "TestNote_*"))
if "api" in a.type:
    name = "issue_api.robot" if "desktop" in a.type else "issue.robot"
    shutil.copyfile(ISSUES / "_template_api" / "issue.robot", dest / name)
for f in dest.iterdir():
    if f.is_file():
        text = f.read_bytes().decode("utf-8").replace("<ID>", a.id).replace('ID = "0000"', f'ID = "{a.id}"')
        f.write_bytes(text.encode("utf-8"))
print(f"สร้าง {dest}: " + ", ".join(sorted(f.name for f in dest.iterdir())))
