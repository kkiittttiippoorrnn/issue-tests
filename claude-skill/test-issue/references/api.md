# REST API (JSON)

ใช้กฎเหล็ก 9 ขั้นเดิมทุกข้อ ต่างเฉพาะจุดต่อไปนี้

**ก่อนเทส**
1. อ่านสัญญาของ API จาก {API_SPEC} (OpenAPI/Swagger, Postman collection, หรือ source ของ controller) — ห้ามเดา endpoint, field, status
2. **ยืนยันเวอร์ชันที่ deploy** บน {API_BASE_URL} ตาม {API_VERSION_SOURCE} ว่ามี fix — ใช้แทนการตรวจ binary ใน Phase 1 ข้อ 4 · ยืนยันไม่ได้ → บอก user ตรงๆ ก่อนเทส
3. {API_BASE_URL} ต้องเป็น environment ทดสอบ — เป็น production หรือไม่แน่ใจ → หยุดถาม user
4. token ของ user ทดสอบอยู่ใน environment variable ตาม {API_AUTH} (user ตั้งเองใน `local.ps1`) — ห้ามขอให้วาง token ในแชท ห้ามเขียนลง `.robot` / `notes.md` ห้ามพิมพ์ค่าออกมา

**ออกแบบ TC** — ชุดลง issue ตาม spec ก่อน แล้วเลือกข้อที่เกี่ยวกับ fix จากรายการนี้เป็นชุดเทสเพิ่ม (ไม่ต้องทำครบทุกข้อ)
- สำเร็จ: status, field ครบ, ชนิดข้อมูลและค่าถูก · ตรงกับ {API_SPEC}
- input ผิด: ขาด field บังคับ, ผิดชนิด, ค่าขอบ (0, ติดลบ, ยาวเกิน), ภาษาไทย/อักขระพิเศษ → 4xx พร้อมข้อความที่เข้าใจได้ ไม่ใช่ 500
- สิทธิ์: ไม่มี token (401), สิทธิ์ไม่พอ (403), ใช้ token ของ user A อ่าน/แก้ข้อมูลของ user B ต้องไม่ได้ (`token_env=`)
- ไม่พบข้อมูล (404), ข้อมูลซ้ำ/ชนกัน (409), ส่ง request เดิมซ้ำ
- รายการ: หน้าแรก/หน้าสุดท้าย, filter, การเรียง, ไม่มีข้อมูล
- request ที่แก้ข้อมูล: ตรวจ DB ก่อน → หลัง และเมื่อ fail ต้องไม่มีข้อมูลค้างครึ่งทาง

**◆ Gate ก่อนส่ง request ที่แก้ข้อมูล (POST/PUT/PATCH/DELETE)**
- แจ้ง: environment, method + path, body (ปิดบังข้อมูลลับ), ข้อมูลที่จะเปลี่ยน, วิธีคืนค่า → รอ user อนุญาต
- ได้รับอนุญาตแล้วจึงตั้ง `$env:API_ALLOW_WRITE='1'` เฉพาะคำสั่งรันนั้น แล้วลบออกหลังรัน — ห้ามตั้งค้างใน `local.ps1`
- GET ที่มีผลข้างเคียง (ส่งอีเมล, เริ่มงาน, เปลี่ยนสถานะ) นับเป็นการแก้ข้อมูล ต้องขออนุญาตเหมือนกัน (library กันให้ไม่ได้)
- จด id ที่สร้างลง `notes.md` และใส่การคืนค่าใน `rollback.sql` (หรือ request DELETE ที่ user อนุญาต)
- ไม่ทำ load test / ยิงถี่ เว้นแต่ user สั่งและยืนยัน environment แล้ว

**สร้างและรัน**
1. `python -X utf8 tools\new_issue.py <ID> --type api` (issue ที่มีทั้งหน้าจอและ API: `--type desktop api` → ได้ `issue.robot` + `issue_api.robot`)
2. ใช้ keyword จาก `libraries\ApiClient.py`: Send Request · Status Should Be · Get Json Value · Json Should Be · Json Should Have Fields · Response Time Should Be Below · Save Token From Response (login)
   - ห้ามเก็บ token/password ใส่ตัวแปร Robot หรือเขียนเป็นค่าตรงๆ ใน `.robot` — Robot เขียนค่าเหล่านั้นลง `log.html` / `output.xml`
3. TC ที่แก้ข้อมูลใส่ tag `write` → `.\run.ps1 -Issue <ID> -DryRun` → `.\run.ps1 -Issue <ID> -Exclude write` → Gate → รัน `-Include write`
   - ชุดที่มี `write` **ห้ามใช้ `-RerunFailed`** (ส่งซ้ำ = ข้อมูลซ้ำ) · timeout ไม่ได้แปลว่าไม่บันทึก → เช็ค DB ก่อนส่งใหม่
4. หลักฐาน: request/response อยู่ที่ `evidence\<วันเวลา>\api\*.json` (ปิดบัง token/password ตามชื่อ key) — ข้อมูลส่วนบุคคลไม่ถูกปิดบัง ตรวจก่อนแนบ issue · ทำรูปตารางลงรายงานด้วย `HlMark.table()`
5. อ่านผลด้วย `python -X utf8 tools\run_summary.py <ID>` · fail ให้แยก: test ผิด (path/ข้อมูล/token หมดอายุ) · environment ล่ม (502/503/timeout) · API ผิดจริง

issue ที่แก้ทั้งหน้าจอและ API → เทส API ก่อน แล้วค่อย UI · ผลของ API อย่างเดียวห้ามสรุปว่าหน้าจอผ่าน
