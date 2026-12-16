*** Settings ***
Documentation    <ID> - <ชื่อ issue> (API)
...              build/deploy: <เวอร์ชันที่มี fix> | environment: <ชื่อ environment ทดสอบ>
Library          ApiClient.py    ${API_BASE_URL}    AS    API
# DB check (SELECT อย่างเดียว) — ดู libraries/README.md
# Library        AppDatabase.py    ${DB_SERVER}    ${DB_NAME}    ${DB_UID}    ${DB_PWD}
Test Tags        issue-<ID>    api


*** Variables ***
${API_BASE_URL}    %{API_BASE_URL=}


*** Test Cases ***
ISSUE-<ID>-TC1 - <อ่านข้อมูลสำเร็จ>
    [Documentation]    Expected: <ผลที่ต้องได้จาก Test Scenario>
    [Tags]    TC1
    API.Send Request    GET    /<resource>/<id>    expected_status=200
    API.Json Should Have Fields    <field>
    API.Json Should Be    <field>    <ค่าที่คาดหวัง>

ISSUE-<ID>-TC2 - <ไม่มี token ต้องถูกปฏิเสธ>
    [Documentation]    Expected: 401
    [Tags]    TC2
    API.Send Request    GET    /<resource>/<id>    auth=False    expected_status=401

ISSUE-<ID>-TC3 - <สร้าง/แก้ข้อมูล>
    [Documentation]    Expected: <status + ข้อมูลใน DB> · ต้องได้รับอนุญาตก่อน (API_ALLOW_WRITE=1)
    [Tags]    TC3    write
    ${body}=    Create Dictionary    <field>=<ค่า>
    API.Send Request    POST    /<resource>    body=${body}    expected_status=201
    ${id}=    API.Get Json Value    id
    Log    สร้าง id ${id} (จดลง notes.md เพื่อใช้ตอน rollback)
    # <ตรวจ DB ว่าบันทึกถูกต้อง>
