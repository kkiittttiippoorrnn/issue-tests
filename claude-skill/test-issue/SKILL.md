---
name: test-issue
description: ทดสอบ issue แบบครบวงจรสำหรับ Tester (Azure DevOps หรือ Jira) — อ่าน issue/Test Scenario → แยกประเภท (Desktop / API / DB ...) → หา build ที่มี fix → เตรียม/mock DB (ขออนุญาต) → ตาราง Coverage + Test Case → เทสตามประเภทด้วย Robot Framework → สรุป Pass/Fail + rollback. ใช้เมื่อ "/test-issue <ID>", "/test-issue <ID> api", "เทส issue นี้ให้", "เทส API ของ issue นี้", "ทดสอบตาม test scenario"
args: "<IssueID> [manual|desktop|api]"
version: "3.0"
---

> **test-issue เวอร์ชัน 3.0** (2026-12-16) — ประวัติอยู่ใน `CHANGELOG.md` (ไม่ต้องอ่านตอนเทส)

เมื่อ user เรียก `/test-issue <ID> [manual|desktop|api]` ทำตามขั้นตอนนี้ **ทีละ phase** ตอบเป็นภาษาของ user

### ⛔ กฎเหล็ก: ลำดับต่อ 1 issue (◆ = ต้องหยุดรอ user)
**บังคับทุก issue — ห้ามข้ามขั้น ห้ามสลับลำดับ ห้ามรวบหลายขั้นในครั้งเดียว**
- ขั้น ◆ ต้องได้คำตอบจาก user ในข้อความใหม่ก่อนไปขั้นถัดไป — การอนุญาตขั้นหนึ่งไม่นับเป็นการอนุญาตขั้นอื่น (อนุญาต mock ≠ อนุญาตเริ่มเทส ≠ อนุญาต rollback)
- ข้ามขั้นได้เฉพาะเมื่อ user **สั่งชัดเจน** ให้ข้ามขั้นนั้น (เช่น "ไม่ต้องทำ automate") → จดคำสั่ง + เหตุผลลง `notes.md` ทุกครั้ง
- ข้อยกเว้นเฉพาะ user/องค์กร (เช่นช่วงเวลาที่เริ่มเทสได้ทันที) ต้องเขียนไว้ใน `local.md` เท่านั้น — ห้ามอนุมานเอง
- ขั้นไหนทำไม่ได้ (ไม่มีสิทธิ์ / build ไม่มี fix / แอปเปิดไม่ได้) → หยุดที่ขั้นนั้น แจ้ง user พร้อมสาเหตุ ห้ามข้ามไปขั้นถัดไป
- ทุกครั้งที่รายงานความคืบหน้า บอกว่าอยู่ขั้นไหน (เช่น "ขั้น 5/9")

1. เริ่ม session ใหม่ (`/clear`) → `/test-issue <ID>`
2. อ่าน issue → แยกประเภท → ตรวจ fix/build จาก binary จริง + เช็คว่าโฟลเดอร์ที่ใช้รันคือ build นั้น → เช็ค DB/SP
3. หาเงื่อนไขบั๊ก → query DB → ◆ ขออนุญาต mock (SQL + ค่าเดิม + `rollback.sql`)
4. ◆ ส่งประเภท issue + ตาราง Coverage + Test Case 2 ชุด แล้วรอคำว่า "เริ่ม"
5. ◆ แจ้งก่อนคุมหน้าจอ (โหมด api: แจ้ง environment + รายการ request ที่แก้ข้อมูล) → เทสทีละ TC (หน้าจอ + DB + หลักฐาน) · fail ต้องแยก test พัง vs ระบบพัง
6. สรุปผล TC + ข้อความแปะ issue tracker → รายงาน `TestResult_<ID>.html` + `TestNote_<ID>.html`
7. Automate ก่อน rollback: `issue.robot` + `setup.sql` → DryRun → ◆ รันจริงผ่าน → ◆ user รันจาก terminal ของ user เองผ่าน 1 รอบ
8. ◆ ขออนุญาต rollback → รัน + SELECT ยืนยัน
9. บันทึก `notes.md` (ผล / rollback / automate / วิธีรัน) → ◆ user แจ้งผลใน issue tracker เอง

> **ก่อนเริ่ม: อ่าน `local.md` ในโฟลเดอร์เดียวกับไฟล์นี้** — ค่าในวงเล็บปีกกา ({APP_NAME}, {SOURCE_REPO}, ...) และกติกาเฉพาะระบบอยู่ในนั้น
> ไม่มี `local.md` → หยุด บอก user ให้ทำตาม `ADAPTING.md` ที่ root ของ repo (คัดลอก `local.example.md` แล้วกรอก) — ห้ามเดา path/ชื่อระบบ
>
> **คำสั่ง**
> - `/test-issue <ID>` — แยกประเภทเอง แล้วทำตามโมดูลที่ตรง (หัวข้อ "แยกประเภท")
> - `/test-issue <ID> desktop` / `api` — user กำหนดประเภทเอง ใช้ตามนั้น · เห็นว่าไม่ตรงกับ issue ให้แจ้งพร้อมเหตุผล แต่ไม่เปลี่ยนเอง
> - `/test-issue <ID> manual` — ไม่รันเอง: ให้ขั้นตอนทีละ TC ให้ user กด แล้วตรวจ DB หลังแต่ละ TC
>
> **หลักที่ใช้ตลอด**
> - user เป็น Tester ต้องการผลเทส/bug report ไม่ใช่ให้แก้โค้ดของระบบที่เทส
> - **Gate ที่ต้องหยุดถาม:** (1) ก่อนแก้ข้อมูล/option ใน DB ทุกครั้ง (2) ก่อนรัน UI ครั้งแรกของ session / ก่อนส่ง API request ที่แก้ข้อมูล (3) ก่อน rollback (4) ก่อน git commit/push
> - ห้ามตัดสิน Pass จากสิ่งที่ไม่ได้ตรวจจริง — แยก "ตรวจแล้ว" กับ "อ้างอิงผล Dev / user ยืนยัน" ให้ชัด
> - Report ผลจริงตามที่เห็น ถ้า fail ให้แนบ output/หลักฐาน
> - **ข้อมูลองค์กรห้ามขึ้น git:** `issues/<ID>/`, `local.md`, `local.ps1` ถูก .gitignore — ไฟล์อื่นใน repo (SKILL.md, README, resources, libraries) ต้องเขียนแบบทั่วไป ไม่มี path/ชื่อระบบ/ข้อมูล DB ขององค์กร

---

## แยกประเภท — เลือกโมดูลที่ต้องอ่าน

1. แยกเบื้องต้นจากเนื้อหา issue (หลัง Phase 0) แล้ว**ยืนยันด้วยไฟล์ที่ fix แก้จริง** (Phase 1 ข้อ 3) จากนั้นอ่านโมดูลก่อนทำ Phase 1 ข้อ 4 (API ตรวจเวอร์ชันคนละวิธี) — หัวข้อ issue อย่างเดียวไม่พอ
2. issue หนึ่งมีได้หลายประเภท → ทำทุกประเภทที่เกี่ยว ลำดับ: DB → API → หน้าจอ
3. แจ้งประเภท + เหตุผลพร้อม Test Case (ขั้น 4) ให้ user แก้ได้ก่อน "เริ่ม" · ไม่มั่นใจและมีผลต่อวิธีเทส → ถามทันที

| ประเภท | สัญญาณ | อ่าน |
|---|---|---|
| Desktop | แก้ form / xaml / Designer, ขั้นตอนอ้างหน้าจอโปรแกรม | `references/desktop.md` |
| API | แก้ controller / route / DTO, issue ระบุ endpoint | `references/api.md` |
| DB / SP / รายงาน | แก้ SQL, stored procedure, query | Phase 2 + "ทุกประเภท" ใน Phase 3 (ตรวจผ่านหน้าจอหรือ API ที่เรียกใช้ด้วย) |
| Web, Mobile, Performance | แก้หน้าเว็บ / แอปมือถือ / เรื่องความเร็ว | **ยังไม่มีโมดูล** → บอก user แล้วเสนอ `manual` ห้ามทำเหมือนรองรับ |

โหมด `manual` ไม่ต้องอ่าน `desktop.md` จนกว่าจะทำ automate

**อ่านเมื่อถึงขั้น ไม่อ่านล่วงหน้า:** `references/test-design.md` (ก่อนขั้น 4 ทุก issue) · `references/report.md` (ขั้น 6) · `references/automate.md` (ขั้น 7)

## ประหยัด token (ห้ามใช้เป็นเหตุผลข้ามขั้น ◆, การตรวจ DB หรือหลักฐาน)
- ไฟล์ที่อ่านแล้วใน session ไม่อ่านซ้ำ · โค้ดอ่านเฉพาะ diff ของ fix แล้วค้นต่อเฉพาะจุด
- ผลรันใช้ `python -X utf8 tools\run_summary.py <ID>` — ไม่เปิด `output.xml` / `log.html` ทั้งไฟล์
- ตรวจหน้าจอด้วยข้อความ/ค่าก่อน เปิดดูรูปเฉพาะตอน fail หรือทำหลักฐาน และ crop ก่อนเปิด
- DB/API: เลือกเฉพาะ field ที่ตรวจ + จำกัดจำนวนแถว (`TOP` / `LIMIT`) · ผลยาวให้บันทึกลงไฟล์แล้วอ่านเฉพาะส่วน
- สร้างโฟลเดอร์ issue ด้วย `tools\new_issue.py` ไม่พิมพ์แม่แบบเอง · จดสถานะลง `notes.md` ให้ session ใหม่ทำต่อได้

---

## Phase 0 — โหลด context

1. อ่าน `local.md` และ {TEST_INFO}
2. อ่าน issue ตาม {ISSUE_TRACKER} (Description, comment ของ Dev, Test Scenario ตาม {TEST_SCENARIO_SOURCE}, attachments)
   - `<ID>` = เลข issue ตาม {ISSUE_KEY_FORMAT} ใช้ตามจริงทุกที่ (โฟลเดอร์ `issues\<ID>\`, ชื่อ test `ISSUE-<ID>-TC<n>`, tag `issue-<ID>`) เช่น AzDO `12345` / Jira `POS-123`
   - **Jira:** Test Scenario อาจกระจายหลายที่ — Description, custom field, Acceptance Criteria, sub-task, หรือ Test issue ที่ link ไว้ (Xray/Zephyr) → อ่านให้ครบแล้วสรุปว่าใช้จากที่ไหน · ดู comment + Development panel (branch/PR) · Jira Cloud ผ่าน MCP ยังไม่ authenticate → บอก user ให้เชื่อมต่อ (`/mcp`) หรือวางเนื้อหามา
   - **Azure DevOps:** ดู field Test Scenario + comment + relations (PR / Fixed in Commit)
   - อ่านไม่ได้ / ไม่มีสิทธิ์ → ขอให้ user วาง: รายละเอียดจาก Dev + Test Scenario + DB ที่ใช้
3. user ไม่ได้บอก DB → ถาม (ห้ามเดา) ค่าเริ่มต้นที่เสนอได้คือ DB ใน {TEST_INFO}

## Phase 1 — ตรวจ fix และ build

1. หา commit ของ fix ตาม {FIX_LINK_SOURCE} (PR/commit ที่ link กับ issue) หรือ `git log --all --grep "<ID>"` ใน {SOURCE_REPO} หลัง `git fetch -q origin`
   - Jira: key (`POS-123`) อยู่ใน commit/branch ตาม smart commit — grep ตรงได้ · AzDO: เลขล้วนชนกับเลขอื่นง่าย → grep `#<ID>` หรือ `AB#<ID>` แล้วยืนยันกับ PR ที่ link ไว้
2. `git branch -r --contains <sha>` → fix อยู่ branch ไหน
3. `git show <sha>` → แก้ module ไหน + string/logic ที่เปลี่ยน
4. หา build ใน {BUILD_DROP} (ใหม่สุดก่อน) แล้ว **พิสูจน์จาก binary จริง** ว่ามี fix:
   - fix เปลี่ยน string (SQL/ข้อความ) → `python -c` เปิดไฟล์แบบ rb แล้วหา string ใหม่ (encoding ตาม {BINARY_STRING_ENCODING}) เทียบกับ string เก่า
   - logic ที่ไม่มี string ให้เทียบ → ใช้ timestamp ไฟล์เทียบกับเวลา commit + บอก user ว่ายืนยันไม่ได้ 100%
5. เทียบเวอร์ชัน DB ({DB_VERSION_SOURCE}) กับเวอร์ชัน build
6. สรุป: build ไหนมี fix (ใช้เทส) / build ไหนยังเป็นโค้ดเก่า (ใช้ reproduce ได้)

## Phase 2 — เตรียมข้อมูลทดสอบ

1. อ่านโค้ดจุดที่แก้ → หา **เงื่อนไขที่ทำให้ bug เกิด** (ข้อมูล / option gate — วิธีหา option ใน {OPTION_LOOKUP})
2. Query DB (read-only ด้วย {DB_QUERY_TOOL}) ว่าข้อมูลปัจจุบันเข้าเงื่อนไขหรือยัง
3. ต้อง mock → **Gate: เสนอ SQL + ค่าเดิม แล้วรอ user อนุญาต**
   - เขียน rollback script (ค่าเดิมแบบตายตัว) ที่ `issues\<ID>\rollback.sql` (ยังไม่มีโฟลเดอร์ → `python -X utf8 tools\new_issue.py <ID> --type <ประเภท>`) แล้วบอก path
   - รันใน transaction แล้ว SELECT ยืนยันผลทุกครั้ง
   - เลือกค่า mock ให้ **แยกแยะได้** (ค่าจากแต่ละแหล่งต่างกัน) เพื่อพิสูจน์ว่าระบบอ่านถูกแหล่ง
4. จบ phase: สรุปข้อมูลที่ใช้เป็นชื่อที่ user เห็นบนจอ

## Phase 3 — ทดสอบ

ทำตามโมดูลของประเภทที่เลือก (`references/desktop.md`, `references/api.md`) · ทำ Smoke ก่อน TC แรก

### โหมด manual

- ให้ขั้นตอนทีละ TC เป็นชื่อที่ user เห็นบนจอ + ผลที่ต้องได้
- รอ user บอก "เสร็จ" → query DB ด้วย filter เวลา/ID ล่าสุด (ไม่เดา ID) แล้วสรุปผลต่อ TC — ตารางหลักฐานดู {EVIDENCE_TABLES}
- ไม่เจอ activity ใน DB → บอกตรงๆ (อาจยังไม่บันทึก / แอปต่อคนละ DB)

### ทุกประเภท
- ก่อนสรุปว่าค่าไหน "ตรวจจาก DB ไม่ได้" ให้หาก่อนว่าค่านั้นถูกบันทึกลง DB หรือไม่ ({PERSISTED_VALUE_LOOKUP})
- ข้อสังเกตที่ไม่เกี่ยวกับ fix → แยกหัวข้อ "ข้อสังเกต (ไม่เกี่ยวกับใบนี้)" ไม่ปนกับผล TC

## Phase 4 — สรุปผล

1. ผลต่อ TC: ✅ Pass / ❌ Fail / ⚠️ ตรวจได้บางส่วน + หลักฐาน (ID, ค่าใน DB, path report/screenshot)
2. Build + DB ที่ใช้, ข้อมูล mock ที่ยังค้าง, หัวข้อ Coverage ที่ "เทสไม่ได้" · รายงาน HTML และ Bug report ตาม `references/report.md`
3. ข้อความสั้นพร้อมแปะใน issue tracker (ไม่ใช้ตาราง) ตาม {RESULT_POST_FORMAT}
   - Jira Cloud: Markdown (`**ตัวหนา**`, `- รายการ`) · Jira Server/DC: wiki markup (`*ตัวหนา*`, `* รายการ`, `{code}...{code}`) · AzDO: ข้อความธรรมดา/HTML
   - ข้อความอ้างไฟล์แนบ `TestResult_<ID>.html` / `TestNote_<ID>.html` — Claude ไม่โพสต์/ไม่เปลี่ยนสถานะ issue เอง (user ทำ ตามกฎเหล็กขั้น 9)
4. **Automate ก่อน rollback ทุก issue** (ข้อมูล mock ยังอยู่) → ทำตาม `references/automate.md` · user สั่งข้ามได้ จดเหตุผลใน `notes.md`
5. **Gate:** ถามก่อนรัน rollback → รันแล้ว SELECT ยืนยันค่ากลับเป็นค่าเดิม
6. อัปเดต `issues\<ID>\notes.md` ด้วยผลสุดท้าย + สถานะ rollback + สถานะ automate; test เก็บไว้เป็น regression — รันซ้ำด้วย `.\run.ps1 -Issue <ID>`
7. โหมด manual ก็สร้าง `notes.md` + `rollback.sql` และทำ automate ตามข้อ 4 เหมือนกัน
8. user สั่ง commit → `git status` ก่อน ต้องไม่มี `issues/<ID>/`, `local.md`, `local.ps1` หลุดเข้า stage

---

## รูปแบบผลงาน (ใช้ทุก issue — ถ้า user สั่งต่างจากนี้ให้ทำตาม user)

### ลำดับการทำงาน
- issue ใหม่: วิเคราะห์ + เตรียม/mock เสร็จ → **ส่งประเภท + ตาราง Coverage + Test Case แล้วหยุดรอคำว่า "เริ่ม"** (การอนุญาต mock ≠ อนุญาตเริ่มเทส)
- แยก TC 2 ชุด: **ชุดลง issue** = ครอบคลุม spec / Test Scenario เท่านั้น · **ชุดเทสเพิ่ม** = จุดที่อาจกระทบจากโค้ดที่แก้ (edge case, ฟังก์ชันรอบๆ, option ปิด/เปิด) — เทสจริงทั้งคู่; ถ้า user เลือกชุดไหนใช้ชุดนั้น
- ต้องสลับลำดับทำ TC → เรียงเลข TC ใหม่ตามลำดับที่ทำจริง (1, 2, 3 ...)
- 1 issue ต่อ 1 session — จบแล้วจดสถานะลง `notes.md` แนะนำ `/clear`; ดูโค้ดเฉพาะ diff, crop รูปก่อนเปิดดู, สรุปสั้น

### รูปแบบ Test Case (ทุกครั้งที่แสดง รวมถึงแสดงซ้ำ/รายงานผล)
ข้อความใน code block (copy ไปวางได้) ไม่ใช้ตาราง ไม่ใช้ "TC1" และ **ทุกข้อมีครบ 3 ส่วนเสมอ** แม้ user บอก "เอาแค่ Step":
```
รายชื่อ Test Case
Test Case 1: <ชื่อ>
Test Case 2: <ชื่อ>

----------------------------------------------
Test Case 1: <ชื่อ>
Step
  เข้าสู่ระบบ ... → เมนู → หน้า
  ทำ ...
ผลลัพธ์ที่คาดหวัง
  ...
ผลการทดสอบ
  (ว่างไว้ตอนสรุป TC / ใส่ผลตอนรายงาน)
```

### Mock / DB ทดสอบ
- DB ทดสอบไม่ต้องสร้างตาราง backup (zz_*) — จดค่าเดิมแบบตายตัวใน `rollback.sql` แทน (ยังต้องขออนุญาตก่อนแก้)
- การกดบันทึกในหน้าตั้งค่าของแอปอาจแก้ DB เกินค่าที่ติ๊ก (ลบ/สร้างแถวใหม่) → snapshot ตาราง option ก่อน-หลังด้วย diff แล้วเพิ่มลง rollback
