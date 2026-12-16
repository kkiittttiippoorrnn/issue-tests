# Automate เก็บเป็น regression (ขั้น 7)

**ทำ Automate เก็บไว้ทุก issue (ก่อน rollback — ข้อมูล mock ยังอยู่)** — แม้เทสรอบแรกจะทำแบบ manual หรือสคริปต์ชั่วคราว
- `issues\<ID>\issue.robot` 1 test ต่อ TC (ชื่อ/tag ตาม `desktop.md`) ใช้ขั้นตอนที่ **ผ่านจริงแล้ว** ในรอบเทส (locator, การรอ, หน้าต่างที่ระบุ) ไม่ต้องสำรวจใหม่
- ทุก test มี assertion อัตโนมัติ: หน้าจอ (หน้าต่าง/ข้อความที่ต้องเห็น + ไม่มี error dialog) และ DB (SELECT ก่อน → หลัง) — ห้ามมี test ที่แค่กดโดยไม่ตรวจ
- งาน API: แทนหน้าจอด้วยการตรวจ status + ค่าใน JSON · TC ที่แก้ข้อมูลใส่ tag `write` และรันตาม Gate ใน `api.md` (ไม่ใช้ `-RerunFailed`)
- ขั้นที่ไวต่อเวลา/input จริง (เช่น Auto Logout) เรียก `tools\ui_step.py` ผ่าน `Run Process` ได้
- `issues\<ID>\setup.sql` = ตั้งข้อมูล/option ให้อยู่ในสถานะพร้อมเทส (คู่กับ `rollback.sql`) — regression ต้องรันซ้ำได้หลัง rollback
- TC ที่เทสไม่ได้ (N/A) → `Skip` พร้อมเหตุผล · TC ที่ต้องปิดเปิดแอป/เปลี่ยน option → tag แยก (เช่น `restart`) ให้เลือกรัน
- DryRun → **Gate (รัน UI)** → รันจริง 1 รอบให้ผ่านทั้งหมด → จด `.\run.ps1 -Issue <ID>` + เวลาที่ใช้ + เงื่อนไขก่อนรัน ลง `notes.md`
- **ต้องผ่านในสภาพแวดล้อมเดียวกับที่ user จะรัน** — ผ่านจาก runner/Task ของ Claude อย่างเดียวยังไม่นับว่าเสร็จ: ให้ user รันคำสั่งที่ส่งให้จาก terminal ของ user เอง (เช่น CMD แบบ Admin) แล้วผ่าน 1 รอบ
  - สาเหตุที่ผ่านใน runner แต่ fail ที่ user: encoding ของ console (`Run Process` ต้องใส่ `output_encoding=UTF-8` เมื่อเทียบข้อความนอก ASCII) · หน้าต่าง terminal ของ user บังแอป (การคลิกต้องยกหน้าต่างแอปขึ้นก่อน) · venv/robot คนละตัวกับที่ runner ใช้
  - คำสั่งที่ให้ user ต้องเป็นของ shell ที่ user ใช้จริง (CMD: `powershell -ExecutionPolicy Bypass -File run.ps1 -Issue <ID>`) พร้อมคำสั่งเปิด `report.html` ของรอบล่าสุด
- user สั่งข้ามได้ ("ไม่ต้องทำ automate") — ถ้าข้ามให้บันทึกเหตุผลใน `notes.md`
