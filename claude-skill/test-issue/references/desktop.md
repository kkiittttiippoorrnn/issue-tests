# Desktop UI — FlaUI (UIA3) + Robot Framework

**เครื่องมือหลักในการคุม UI = FlaUI (UIA3) ผ่าน `tools\flaui_kit.py`** (v2) — library ไฟล์เดียวใช้ได้ทุกแอป:
- **Robot:** `Library  ${ISSUE_TESTS}/tools/flaui_kit.py  <process>  <exe>  AS  <ชื่อ>` → keyword ทำงานใน process เดียว **ห้ามใช้ `Run Process` เรียกสคริปต์ทีละขั้น** (เสีย 2–6 วิ/ครั้ง) · หลายแอปในชุดเดียวใช้หลาย instance (`AS POS` / `AS HQ`)
- **CLI (เทสสด/สำรวจ):** `python -X utf8 tools\flaui_kit.py --proc <process> [--exe <path>] <คำสั่ง> ... ; <คำสั่ง> ...` — คำสั่งชุดเดียวกับ keyword (`@<หน้าต่าง>`, `k=v`)
- Locator: `id:<AutomationId>` · `name:<Name>` · `type:<ControlType>` รวมด้วย `|` · `#2` = ตัวที่ 2 · หน้าต่าง = AutomationId/Name (รวม dialog ลูก) หรือ `#0` = บนสุด (popup ไม่มีชื่อ)
- keyword หลัก: Start App / Kill App · Wait / Wait Gone / Wait Window / Wait Window Gone · Click (ไม่ขยับเมาส์) / Invoke · Type Text / Set Value / Press Keys (ดึงหน้าต่างขึ้นหน้าสุดก่อนพิมพ์) · **Select Item** (combo/dropdown/checked combo ด้วย element จริง) · Message Box · Close Window / Close Any Window · No Error Dialog · Grid Rows · Rect · Screenshot · Dump · At Point (แปลงพิกัดเดิมเป็น locator)
- ตัวช่วยเฉพาะแอปที่ยังไม่ได้ย้าย ({FLAUI_HELPERS}) ใช้ได้ระหว่างย้าย — งานใหม่เขียนด้วย `flaui_kit` เท่านั้น
- ห้ามเปลี่ยนไปใช้วิธีอื่น (RPA.Windows, pywinauto, MCP คุมหน้าจอ, ให้ user กด/แคปจอ) เพียงเพราะ FlaUI ติดปัญหา — แก้ที่ตัวช่วย FlaUI ก่อน · โหมด manual ใช้เมื่อ user สั่งเท่านั้น
- หา locator จาก **แผนที่หน้าจอ {SCREEN_MAP} / UI tree ที่ export ไว้แล้ว** ก่อนเสมอ — dump สดด้วย FlaUI เฉพาะจุดที่ยังไม่รู้ (ดูลำดับ Locator ด้านล่าง)
- ทำตามหัวข้อ **"ประสิทธิภาพและเวลา"** ท้ายไฟล์นี้ทุกครั้งที่เขียน/แก้ตัวช่วยหรือ `.robot`

repo นี้ (`issue-tests`) มีแค่ส่วนของ issue; keyword พื้นฐานของแอป (launch, login, เมนูหลัก) อยู่ที่ {AUTOMATION_HOME} (อ้างใน .robot ด้วย `${AUTOMATION_HOME}`, repo นี้ด้วย `${ISSUE_TESTS}`) — **ห้ามเขียนไฟล์ issue ลง {AUTOMATION_HOME}**
อ่าน README ของทั้งสองที่ + รายการ keyword ใน {BASE_KEYWORDS} ก่อนเขียน

1. **ใช้ keyword ที่มีอยู่ก่อน** ({BASE_KEYWORDS} + `resources\keywords\issue_common.resource`) — เขียนใหม่เฉพาะที่ขาด
2. **Locator** — ใช้ของที่มีอยู่ก่อน dump สด (เร็วกว่า + ได้ค่าเดิมทุกรอบ):
   1. **แผนที่หน้าจอ {SCREEN_MAP}** + **UI tree ที่ export ไว้แล้ว** จาก {UI_INSPECTOR} — อ่านไฟล์ก่อนเปิดหน้าจอเสมอ
   2. AutomationId ของ control จาก source ({UI_SOURCE_GLOB}) — เมื่อแผนที่ยังไม่มีหน้านั้น
   3. **dump สดด้วย FlaUI เฉพาะจุดที่ยังไม่รู้** หรือ locator จากแผนที่หาไม่เจอ (build ใหม่เปลี่ยนหน้าจอ)
      - dump เฉพาะหน้าต่าง/element นั้น จำกัดความลึก — ห้าม dump ทั้งแอปหรือ dump หน้าที่แผนที่มีอยู่แล้ว
      - **บันทึกผลลง {SCREEN_MAP} ทันที** (ทางเข้า, id, ControlType+Name, ข้อควรระวัง) — เก็บเฉพาะของที่ใช้ซ้ำได้ ไม่เก็บข้อมูลเฉพาะ issue
   4. ให้ user export จาก {UI_INSPECTOR} — เมื่อ dump แล้วยังไม่ได้ (เช่น popup ที่หายเร็ว) บอกชัดว่าหน้าจอไหน จังหวะไหน
   5. พิกัดภายในหน้าต่าง — ทางสุดท้าย + comment ว่าเปราะ (ขึ้นกับความละเอียดจอ) · ใช้ `At Point` แปลงพิกัดเดิมเป็น locator ก่อนเสมอ
   - element ที่ไม่มี id ใช้ ControlType + Name (ตามภาษาบนจอ) · ลิงก์ (LinkLabel) ให้คลิกที่ Hyperlink ลูก ไม่ใช่กลางกรอบ Text
   - การอ่าน**ค่า**บนจอระหว่างเทส (ข้อความใน dialog, ค่าในช่อง, รายการใน grid) ยังอ่านสดตามปกติ — ไม่นับเป็นการ dump
   - ทำตามข้อจำกัด UI ใน `local.md` (เช่นภาษาที่แสดงบนจอ)
3. ไฟล์ที่สร้าง — `python -X utf8 tools\new_issue.py <ID>` (คัดลอกแม่แบบให้) แล้วแก้:
   - `issue.robot` — 1 test ต่อ TC, ชื่อ `ISSUE-<ID>-TC<n> - <คำอธิบาย>`, tag `issue-<ID>` + `TC<n>`
   - `notes.md` — build / DB / mock (ค่าเดิม → ใหม่) / ผล / ข้อสังเกต (อัปเดตตลอดทาง)
   - `rollback.sql` — ค่าเดิมแบบตายตัว
   - keyword ที่ใช้ซ้ำได้ → `resources\keywords\issue_common.resource`, locator → `resources\locators\app_screens.resource` (**เขียนแบบทั่วไป** เพราะขึ้น git — ค่าเฉพาะแอปให้ส่งผ่านตัวแปร)
   - DB check → `libraries\*.py` (SELECT อย่างเดียว, ไม่เจอ → `raise AssertionError`)
   - ทุก test ต้องตรวจ **ทั้งจอ** (`No Error Dialog Should Be Shown`) **และ DB**
4. ค่าเฉพาะ issue (build, DB) ส่งผ่าน environment variable ตามที่ {AUTOMATION_HOME} รองรับ — ไม่แก้ไฟล์ config ของ {AUTOMATION_HOME}:
   ```powershell
   Set-Location <issue-tests>
   $env:<APP_PATH_VAR>='<build dir>'; $env:<DB_NAME_VAR>='<DB>'; .\run.ps1 -Issue <ID> -DryRun
   ```
   - ไฟล์ .ps1 ที่มีอักษรนอก ASCII ต้องบันทึกเป็น UTF-8 **มี BOM** (Windows PowerShell 5.1)
5. รัน `-DryRun` ก่อนเสมอ (เช็ค syntax/keyword โดยไม่เปิดแอป)
6. **Gate (ครั้งแรกของ session):** บอก user ว่าจะคุมเมาส์/คีย์บอร์ด ห้ามแตะเครื่องระหว่างรัน + ให้ปิด {APP_NAME} ที่เปิดค้าง → รอตอบ
7. รันจริง: `.\run.ps1 -Issue <ID> -RerunFailed` (timeout ยาว)
   - แอปรันแบบ Admin แล้ว click ไม่ติด (UIPI) → บอก user ให้รัน terminal แบบ Admin
8. อ่านผลด้วย `python -X utf8 tools\run_summary.py <ID>` (ไม่เปิด `output.xml` ทั้งไฟล์) — fail ให้แยกว่า **test พัง (locator/timing)** หรือ **ระบบพังจริง** ก่อนสรุป
   - test พัง → แก้ test แล้วรันใหม่ (ไม่นับเป็น bug)
   - ระบบพังจริง → เก็บ screenshot + ข้อความ error + ข้อมูล DB เป็นหลักฐาน

## ประสิทธิภาพและเวลา (บังคับ — ใช้กับการเทสสดและ automate)

เป้าหมาย: แต่ละขั้นของ UI ใช้เวลาเป็น "ส่วนของวินาที" ไม่ใช่หลายวินาที · test เดียวเกิน ~60 วิ ต้องหาสาเหตุก่อนส่งงาน

**หาหน้าต่าง / element**
- locator มาจากแผนที่หน้าจอ / export ที่มีอยู่ก่อน — dump สดเฉพาะจุดที่ไม่รู้แล้วบันทึกลงแผนที่ (ลำดับ Locator ใน 3A)
- หาหน้าต่างของแอปด้วย `EnumWindows` + `FromHandle` (≈0.05 วิ) — **ห้าม** `Desktop.FindAllChildren()` (2–3 วิ/ครั้ง)
- ระบุหน้าต่างก่อนค้น element (id ซ้ำข้ามหน้าต่างได้) · cache หน้าต่าง/แท็บที่ใช้ซ้ำในคำสั่งเดียวกัน

**รอแบบมีเงื่อนไข ไม่ sleep ตายตัว**
- ใช้ `wait <element>` / `waitgone <element>` / `until(fn, timeout)` — ไปต่อทันทีที่เงื่อนไขจริง
- sleep ตายตัวได้เฉพาะช่วงสั้น (≤1 วิ) เช่น dropdown/animation · ยกเว้นฟีเจอร์ที่นับเวลาว่าง (ดู Gotcha)
- งานยาวที่มีสัญญาณจบ (sync, export, รายงาน) → รอหน้าต่าง/ไฟล์/แถว DB ที่บอกว่าจบ แทนการ sleep ประมาณเวลา

**คลิก/พิมพ์โดยไม่ลากเมาส์**
- คลิกด้วย `tools\noclick.py` (PostMessage ไปที่หน้าต่างลูก ณ จุดนั้น) — เคอร์เซอร์ไม่ขยับ ไม่บล็อกแม้ปุ่มเปิด modal · ส่ง `pids` ของแอปเสมอ (กันคลิกโดนหน้าต่างอื่น; ถ้าถูกบังจะยกหน้าต่างแอปขึ้นก่อน)
- ปุ่มที่ไม่เปิด modal ใช้ UIA Invoke ได้ · พิมพ์ด้วย `Focus()` + Keyboard หรือ Value pattern (ไม่ต้องคลิกช่องก่อน)
- คีย์บอร์ดไปที่หน้าต่าง foreground เท่านั้น → ดึงหน้าต่างขึ้นหน้าสุดก่อนพิมพ์ (`noclick.activate`) · พิมพ์ทีละ token เว้น ~0.3 วิ (ช่องสแกน/ค้นหาทำงานตอน TextChanged) · id ซ้ำหลายชนิด (เช่น `1001` ใน Save As มีทั้ง ComboBox และ Edit) ระบุ `type:` ด้วย
- DevExpress LookUp: ตั้งข้อความที่ตรงรายการผ่าน Value pattern = เลือกแล้ว (popup ที่เด้งก็คลิกได้) · DevExpress CheckedCombo: เปิด popup → ติ๊ก CheckBox → OK · ปุ่ม Open ใน DevExpress Edit ไม่รับคลิก PostMessage
- control ที่ไม่รับ PostMessage (เช่นปุ่มใน layout บางแบบ) → ปิด dialog ด้วย `WM_CLOSE` / ใช้ pattern ที่เหมาะ — ไม่กลับไปใช้เมาส์จริงถ้าเลี่ยงได้
- ต้องใช้เมาส์จริง → `noclick` ตั้ง FlaUI `Mouse.MovePixelsPerMillisecond` สูงให้กระโดดทันที (ไม่ลาก)

**ลดจำนวนครั้งที่เรียก process**
- automate: เรียก `flaui_kit` เป็น Robot library ใน process เดียว (วัดจริง: 4 test จาก 116 วิ → 21 วิ)
- 1 process (และ 1 ครั้งที่เรียก admin runner) รันหลายขั้นต่อกัน (คั่นด้วย `;` หรือ sequence) — การเริ่ม Python + โหลด FlaUI กิน 2–6 วิ/ครั้ง
- แยกการเรียกเฉพาะจุดที่ต้องดูผลก่อนตัดสินใจขั้นต่อไป

**ไม่ทำซ้ำสิ่งที่ไม่จำเป็น**
- เช็คสถานะก่อนนำทาง — อยู่หน้าเป้าหมายแล้ว (และตั้งค่าไว้แล้ว) ให้ข้าม · ใช้แอปที่เปิดอยู่ต่อ ไม่ปิดเปิด/login ซ้ำ เว้นแต่ต้องโหลด option ใหม่
- เรียง TC ให้ใช้สถานะต่อกันได้ (login เดียว, หน้าเดียว) โดยไม่ทำให้ TC พึ่งผลกันจนแยกรันไม่ได้
- ภาพหลักฐานถ่ายครั้งเดียวให้ครอบหลาย TC ได้ถ้าอยู่หน้าจอเดียวกัน

**DB check หนัก**
- query/SP ที่ช้าบนข้อมูลทั้งหมด → ค่าเริ่มต้นจำกัดช่วง (เช่นย้อนหลัง N วัน) + ตัวแปรเลือกรันแบบเต็ม · งานอิสระกัน (เช่น SP ก่อน/หลังแก้) รันคู่ขนาน · ช่วงที่เลือกต้องมีข้อมูล (ไม่มี → fail ไม่ใช่ผ่านลอยๆ)

**วัดผล**
- หลังรันทุกครั้งอ่านเวลาต่อ test จาก `tools\run_summary.py` แล้วจดลง `notes.md` (เวลารวม + test ที่ช้าสุด) — เทียบกับรอบก่อนเมื่อแก้เพื่อความเร็ว

## Gotcha ของ UI automation (Windows desktop)
- แอปรันแบบ Admin → ตัวกดต้องเป็น Admin ด้วย (UIPI) — ใช้ `tools\admin-runner` (Task Scheduler) ถ้า terminal ไม่ใช่ Admin
- **ฟีเจอร์ที่นับเวลาว่าง (Auto Logout, screen saver)** ใช้ `GetLastInputInfo` — UIA `Invoke` และ FlaUI `Mouse.MoveBy` **ไม่นับเป็น input** (แอปเห็นเครื่องว่างตลอด → logout ทันทีหลัง login) ต้องใช้ `Click()` / `Keyboard.Press` จริง; ระหว่างรอใช้ sleep ไม่ใช่ loop ที่เรียก UIA (ช้า เวลาเพี้ยน); รวมทุกขั้นของ TC ไว้ในคำสั่งเดียว (คั่นคำสั่งแล้วแอปอาจ logout ไปก่อน)
- ปุ่มที่เปิด modal (MessageBox/dialog) → UIA `Invoke` ค้าง ใช้ `tools\noclick.py` (PostMessage) แทน
- หา element ด้วย id ให้ **ระบุหน้าต่าง** (`btnSave@<WindowId>`) — id เดียวกันมีหลายหน้าต่าง ตัวแรกที่เจออาจซ่อนอยู่/คนละหน้า (คลิกพลาดโดยไม่ error)
- ปุ่มเป็นสีเทา (`IsEnabled=False`) → กดไม่มีผล ตรวจก่อนสรุปว่าแอปไม่ตอบสนอง
- script fail → ถ่ายภาพหน้าจอดูสถานะจริงก่อนแก้/รันซ้ำ (มักเป็น dialog ค้าง ไม่ใช่ระบบผิด)
- ผล "แปลก" ให้แยก test พัง vs ระบบพังเสมอ — เช่นวัด idle ของระบบจริง (`tools\ui_step.py` แสดง `sys_idle_ms`) ก่อนสรุปว่าแอปผิด
