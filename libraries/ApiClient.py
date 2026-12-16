"""ApiClient — Robot library สำหรับเทส REST API (JSON) ใช้ได้ทุกระบบ ไม่มีค่าเฉพาะองค์กรในไฟล์นี้

    Library    ApiClient.py    %{API_BASE_URL}    AS    API
    API.Send Request        GET    /orders/1    expected_status=200
    API.Json Should Be      data.items[0].qty    2

ค่าจาก environment (ตั้งใน local.ps1 — ห้ามใส่ token ในไฟล์ .robot / แชท):
- API_TOKEN        token ของ user ทดสอบ (ใช้ตัวแปรอื่นได้ด้วย token_env= เช่นเทสข้ามสิทธิ์)
- API_ALLOW_WRITE  ต้องเป็น 1 จึงจะส่ง POST/PUT/PATCH/DELETE ได้ (ตั้งหลัง user อนุญาตเท่านั้น)

ความปลอดภัย: ส่งได้เฉพาะ base URL ที่กำหนด · ไม่ตาม redirect · ไม่ retry เอง (กันข้อมูลซ้ำ)
· หลักฐานบันทึกที่ <output dir>/api/ โดยปิดบัง token/password ตามชื่อ key (ข้อมูลส่วนบุคคลอื่นไม่ถูกปิดบัง)
"""
import json
import os
import re
import time
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import requests
from robot.api import logger
from robot.libraries.BuiltIn import BuiltIn, RobotNotRunningError

READ_METHODS = {"GET", "HEAD", "OPTIONS"}
SECRET = re.compile(r"pass(word|wd)?$|pwd|secret|token|authorization|cookie|api[-_]?key|^pin$", re.I)
MASK = "***"


def redact(value):
    if isinstance(value, dict):
        return {k: MASK if SECRET.search(str(k)) else redact(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact(v) for v in value]
    return value


def _redact_url(url):
    p = urlsplit(url)
    query = [(k, MASK if SECRET.search(k) else v) for k, v in parse_qsl(p.query, keep_blank_values=True)]
    return urlunsplit(p._replace(query=urlencode(query, safe="*")))


def _same(actual, expected):
    """เทียบแบบแยกชนิด (true ไม่เท่ากับ 1) — ค่าจาก Robot เป็น string จึงลองแปลงเป็น JSON เมื่อค่าจริงไม่ใช่ string"""
    if isinstance(expected, str) and not isinstance(actual, str):
        try:
            expected = json.loads(expected)
        except ValueError:
            return False
    return isinstance(actual, bool) == isinstance(expected, bool) and actual == expected


class ApiClient:
    ROBOT_LIBRARY_SCOPE = "SUITE"

    def __init__(self, base_url, token_env="API_TOKEN", auth_header="Authorization", auth_prefix="Bearer ", timeout: float = 30):
        self.base_url = base_url.rstrip("/")
        self.token_env, self.auth_header, self.auth_prefix = token_env, auth_header, auth_prefix
        self.timeout = timeout
        self.session = requests.Session()
        self.session.auth = lambda r: r  # กัน requests หยิบรหัสจาก .netrc มาใส่เอง
        self.response = None


    def send_request(self, method, path, body=None, params=None, headers=None, expected_status=None,
                     auth: bool = True, token_env=None):
        """ส่ง request แล้วคืน HTTP status · path เริ่มด้วย / · body = dict หรือ JSON string
        ไม่คืน body เพราะ Robot จะเขียนค่าที่เก็บใส่ตัวแปรลง log.html (token หลุดได้) — อ่านค่าด้วย Get Json Value
        auth=False = ไม่ส่ง token · token_env=<ชื่อตัวแปร> = ใช้ token ของ user อื่น"""
        method = method.upper()
        if not re.match(r"https?://[^/]+", self.base_url):
            raise AssertionError(f"base URL ไม่ถูกต้อง: {self.base_url!r} (ตั้ง API_BASE_URL ใน local.ps1)")
        if not path.startswith("/") or path.startswith("//"):
            raise AssertionError(f"path ต้องเริ่มด้วย / ตัวเดียว และห้ามเป็น URL เต็ม: {path}")
        if method not in READ_METHODS and os.environ.get("API_ALLOW_WRITE") != "1":
            raise AssertionError(f"ยังไม่ได้ส่ง {method} {path}: เป็นคำสั่งที่แก้ข้อมูลได้ ต้องให้ user อนุญาตก่อนแล้วตั้ง API_ALLOW_WRITE=1")
        hdrs = {"Accept": "application/json", **(headers or {})}
        if auth:
            name = token_env or self.token_env
            token = os.environ.get(name)
            if not token:
                raise AssertionError(f"ไม่พบ token ใน environment variable {name} (API ไม่ใช้ token → auth=False)")
            hdrs[self.auth_header] = self.auth_prefix + token
        if isinstance(body, str):
            body = json.loads(body)
        self.response = None
        start = time.perf_counter()
        r = self.session.request(method, self.base_url + path, json=body, params=params, headers=hdrs,
                                 timeout=self.timeout, allow_redirects=False)
        self.elapsed_ms = round((time.perf_counter() - start) * 1000)
        self.response = r
        self._save(method, body, hdrs)
        if expected_status is not None:
            self.status_should_be(expected_status)
        return r.status_code

    def status_should_be(self, expected: int):
        r = self._last()
        if r.status_code != int(expected):
            raise AssertionError(f"HTTP status ได้ {r.status_code} แต่คาดว่า {expected}: {self._preview()}")

    def get_json_value(self, path):
        """คืนค่าตาม path เช่น data.items[0].id · ไม่มี path นั้น = fail"""
        try:
            value = self._last().json()
        except ValueError:
            raise AssertionError(f"response ไม่ใช่ JSON: {self._preview()}") from None
        for key, index in re.findall(r"([^.\[\]]+)|\[(\d+)\]", path):
            try:
                value = value[int(index)] if index else value[key]
            except (KeyError, IndexError, TypeError):
                raise AssertionError(f"ไม่พบ '{path}' ใน response (หยุดที่ '{key or index}'): {self._preview()}") from None
        return value

    def save_token_from_response(self, path, token_env=None):
        """เก็บ token จาก response ของ login ไว้ใช้กับ request ถัดไป โดยไม่เขียนค่าลง log"""
        value = self.get_json_value(path)
        if not isinstance(value, str) or not value:
            raise AssertionError(f"{path} ไม่ใช่ token")
        os.environ[token_env or self.token_env] = value

    def json_should_be(self, path, expected):
        actual = self.get_json_value(path)
        if not _same(actual, expected):
            raise AssertionError(f"{path} ได้ {actual!r} ({type(actual).__name__}) แต่คาดว่า {expected!r}")

    def json_should_have_fields(self, *paths):
        """ทุก path ต้องมีอยู่ (ค่าเป็น null ได้)"""
        for p in paths:
            self.get_json_value(p)

    def response_time_should_be_below(self, milliseconds: int):
        self._last()
        if self.elapsed_ms >= int(milliseconds):
            raise AssertionError(f"ใช้เวลา {self.elapsed_ms} ms เกินเกณฑ์ {milliseconds} ms")

    def _last(self):
        if self.response is None:
            raise AssertionError("ยังไม่มี response — เรียก Send Request ก่อน")
        return self.response

    def _body(self):
        try:
            return self.response.json()
        except ValueError:
            return self.response.text

    def _preview(self):
        b = redact(self._body())
        return (b if isinstance(b, str) else json.dumps(b, ensure_ascii=False))[:500]

    def _save(self, method, body, headers):
        r = self.response
        safe = redact(headers)
        safe[self.auth_header] = MASK if self.auth_header in headers else "(ไม่ส่ง)"
        record = {"request": {"method": method, "url": _redact_url(r.request.url), "headers": safe, "body": redact(body)},
                  "response": {"status": r.status_code, "elapsed_ms": self.elapsed_ms,
                               "headers": redact(dict(r.headers)), "body": redact(self._body())}}
        logger.info(f"{method} {record['request']['url']} -> {r.status_code} ({self.elapsed_ms} ms)")
        try:
            out = os.path.join(BuiltIn().get_variable_value("${OUTPUT DIR}"), "api")
        except RobotNotRunningError:
            return
        os.makedirs(out, exist_ok=True)
        count = len(os.listdir(out)) + 1
        with open(os.path.join(out, f"{count:03d}_{method}_{r.status_code}.json"), "w", encoding="utf-8") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)
