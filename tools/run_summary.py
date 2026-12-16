"""สรุปผลรัน Robot แบบสั้น (แทนการเปิด output.xml / log.html ทั้งไฟล์)
ใช้: python -X utf8 tools/run_summary.py <ID> [--all]     รอบล่าสุดของ issue (ใช้ผล merged ถ้ามี -RerunFailed)
     FLAKY = รอบแรกพังแต่รันซ้ำผ่าน — ต้องหาสาเหตุก่อนสรุปว่า Pass
     --all = แสดงเวลาของทุก test · exit code: 0 = ผ่านหมด, 1 = มี fail, 2 = อ่านผลไม่ได้
"""
import argparse
import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ISSUES = Path(__file__).resolve().parent.parent / "issues"
LIMIT = 400

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("id")
ap.add_argument("--all", action="store_true")
a = ap.parse_args()


def stop(msg):
    print(msg)
    sys.exit(2)


runs = sorted(p for p in (ISSUES / a.id / "evidence").glob("[0-9]*-[0-9]*") if p.is_dir())
if not runs:
    stop(f"ยังไม่มีผลรันของ {a.id}")
run = runs[-1]
xml = next((p for p in (run / "merged" / "output.xml", run / "output.xml") if p.exists()), None)
if not xml:
    stop(f"รอบล่าสุด {run.name} ไม่มี output.xml (รันไม่จบหรือเปิดไม่ขึ้น)")
try:
    root = ET.parse(xml).getroot()
except ET.ParseError:
    stop(f"output.xml ของ {run.name} ไม่สมบูรณ์ (รันไม่จบ)")

rows = []
for t in root.iter("test"):
    st = t.find("status")
    msg, status = st.text or "", st.get("status")
    if msg.startswith("*HTML*"):  # ข้อความจาก rebot --merge
        msg = html.unescape(re.sub(r"<[^>]+>", " ", msg[6:]))
    if status == "PASS" and "Test has been re-executed" in msg:
        status = "FLAKY"
    rows.append((t.get("name"), status, float(st.get("elapsed") or 0), " ".join(msg.split())))
if not rows:
    stop("ไม่มี test ในผลรัน")
count = {s: sum(r[1] == s for r in rows) for s in ("PASS", "FLAKY", "FAIL", "SKIP")}
dry = " [DRYRUN — เช็คแค่ syntax ไม่ใช่ผลเทสจริง]" if run.name.endswith("-dryrun") else ""
print(f"{a.id} รอบ {run.name}{dry}: ผ่าน {count['PASS']} / ผ่านตอนรันซ้ำ {count['FLAKY']} / ไม่ผ่าน {count['FAIL']} / ข้าม {count['SKIP']} · รวม {sum(r[2] for r in rows):.1f} วิ")
for name, status, sec, msg in rows:
    if status != "PASS" or a.all:
        print(f"- {status} {name} ({sec:.1f} วิ)" + (f": {msg[:LIMIT]}{'…' if len(msg) > LIMIT else ''}" if msg else ""))
if not a.all:
    slow = max(rows, key=lambda r: r[2])
    print(f"ช้าสุด: {slow[0]} ({slow[2]:.1f} วิ)")
print(f"ไฟล์: {xml.parent}")
sys.exit(1 if count["FAIL"] else 0)
