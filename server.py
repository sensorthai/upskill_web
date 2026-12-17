#!/usr/bin/env python3
"""
Up-Skill Academy — Static Web Server & Gmail SMTP Email API
Uses Python 3 standard library only (no pip install required).

Usage:
  python server.py          # Start server at http://localhost:8080
  python server.py --test   # Verify Gmail SMTP login credentials
"""

import argparse
import html as html_lib
import json
import os
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(BASE_DIR, ".env")
LEADS_LOG = os.path.join(BASE_DIR, "leads_log.jsonl")
BKK_TZ = timezone(timedelta(hours=7))


def load_env():
    cfg = {}
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    for key in ("GMAIL_USER", "GMAIL_APP_PASSWORD", "MAIL_TO", "PORT"):
        if os.environ.get(key):
            cfg[key] = os.environ[key]
    return cfg


FORM_LABELS = {
    "corporate": "ขอใบเสนอราคา / ปรึกษาหลักสูตรองค์กร",
    "booking": "ขอจองวันจัดอบรม (Training Booking)",
    "student_group": "จัดกลุ่มเรียนเสริมนักเรียน เสาร์–อาทิตย์ (4–5 คน+)",
    "waitlist": "ลงชื่อ Waiting List กลุ่ม 6 (บุคคลทั่วไป B2C)",
    "newsletter": "สมัครรับข่าวสารและบทความ (Newsletter)",
}


def send_gmail(cfg: dict, form_type: str, fields: dict):
    user = cfg.get("GMAIL_USER", "")
    password = cfg.get("GMAIL_APP_PASSWORD", "")
    mail_to = cfg.get("MAIL_TO") or user
    if not user or not password:
        raise RuntimeError("Missing GMAIL_USER or GMAIL_APP_PASSWORD in .env")

    now_str = datetime.now(BKK_TZ).strftime("%d/%m/%Y %H:%M:%S (UTC+7)")
    label = FORM_LABELS.get(form_type, form_type)

    msg = EmailMessage()
    msg["Subject"] = f"[Up-Skill Academy] {label}"
    msg["From"] = f"Up-Skill Academy Web <{user}>"
    msg["To"] = mail_to

    # Set Reply-To if sender email is present
    for k, v in fields.items():
        if isinstance(v, str) and "@" in v and "." in v:
            msg["Reply-To"] = v.strip()
            break

    plain_lines = [
        f"รายการใหม่จากเว็บไซต์ Up-Skill Academy",
        f"ประเภท: {label}",
        f"เวลา: {now_str}",
        "-" * 48,
    ]
    rows_html = []
    for k, v in fields.items():
        val = str(v).strip() if v is not None else "-"
        plain_lines.append(f"{k}: {val}")
        rows_html.append(
            f"<tr>"
            f"<td style='padding:10px 14px;border-bottom:1px solid #e2e8f0;font-weight:600;color:#0b1f3a;width:36%;background:#f8fafc;'>{html_lib.escape(str(k))}</td>"
            f"<td style='padding:10px 14px;border-bottom:1px solid #e2e8f0;color:#334155;'>{html_lib.escape(val).replace(chr(10), '<br>')}</td>"
            f"</tr>"
        )

    html_body = f"""<!DOCTYPE html>
<html lang="th"><body style="font-family:'Segoe UI',Tahoma,sans-serif;background:#f1f5f9;padding:24px;color:#0f172a;">
  <div style="max-width:620px;margin:0 auto;background:#ffffff;border-radius:16px;overflow:hidden;border:1px solid #e2e8f0;">
    <div style="background:linear-gradient(135deg,#061121,#1d4ed8);color:#ffffff;padding:22px 24px;">
      <div style="font-size:12px;letter-spacing:1px;text-transform:uppercase;color:#67e8f9;font-weight:700;">UP-SKILL ACADEMY • NEW LEAD</div>
      <h2 style="margin:6px 0 0;font-size:20px;">{html_lib.escape(label)}</h2>
      <div style="font-size:12px;color:#cbd5e1;margin-top:4px;">เวลาที่ส่ง: {now_str}</div>
    </div>
    <div style="padding:20px 24px;">
      <table style="width:100%;border-collapse:collapse;font-size:14px;border:1px solid #e2e8f0;border-radius:8px;overflow:hidden;">
        {''.join(rows_html)}
      </table>
    </div>
    <div style="padding:14px 24px;background:#f8fafc;font-size:12px;color:#64748b;border-top:1px solid #e2e8f0;">
      ส่งอัตโนมัติจากเว็บไซต์ Up-Skill Academy (up-skill.asia)
    </div>
  </div>
</body></html>"""

    msg.set_content("\n".join(plain_lines))
    msg.add_alternative(html_body, subtype="html")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)

    # Local JSONL lead backup
    with open(LEADS_LOG, "a", encoding="utf-8") as logf:
        logf.write(json.dumps({
            "timestamp": now_str,
            "formType": form_type,
            "fields": fields,
        }, ensure_ascii=False) + "\n")


class UpSkillHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def _send_cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors()
        self.end_headers()

    FIELD_LABELS = {
        "name": "ชื่อ–นามสกุล",
        "email": "อีเมล",
        "company": "บริษัท / องค์กร",
        "organization": "องค์กร / สถานศึกษา",
        "trainees": "จำนวนผู้เข้าอบรม",
        "role": "ตำแหน่ง / ฝ่ายงาน",
        "format": "รูปแบบการจัดอบรม",
        "topic": "หัวข้อ / หลักสูตรที่สนใจ",
        "course": "หลักสูตร",
        "duration": "ระยะเวลา",
        "preferred_date": "วันที่คาดว่าจะจัดอบรม",
        "preferred_time": "รูปแบบ / ช่วงเวลาที่สะดวก",
        "location": "สถานที่จัดอบรม",
        "contact_name": "ชื่อผู้ติดต่อ",
        "contact_info": "เบอร์โทร / ช่องทางติดต่อกลับ",
        "day_pref": "วันเรียนที่ต้องการ",
        "time_slot": "ช่วงเวลาที่ต้องการ",
        "group_size": "จำนวนนักเรียนในกลุ่ม",
        "grade": "ระดับชั้นของนักเรียน",
        "parent_name": "ชื่อผู้ปกครอง",
        "consent": "ยินยอมตามนโยบาย PDPA",
    }

    def do_POST(self):
        if self.path not in ("/api/send-email", "/api/leads"):
            self.send_response(404)
            self._send_cors()
            self.end_headers()
            self.wfile.write(b'{"ok":false,"error":"Not found"}')
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            body = json.loads(raw)
            if "fields" in body and isinstance(body["fields"], dict):
                form_type = body.get("formType", body.get("type", "general"))
                raw_fields = body["fields"]
            else:
                form_type = body.get("type", body.get("formType", "general"))
                raw_fields = {k: v for k, v in body.items() if k not in ("type", "formType")}

            if not raw_fields:
                raise ValueError("Missing form fields")

            fields = {}
            for k, v in raw_fields.items():
                label = self.FIELD_LABELS.get(k, k)
                if k == "consent":
                    v = "ยินยอมแล้ว" if v else "ไม่ระบุ"
                fields[label] = v

            cfg = load_env()
            send_gmail(cfg, form_type, fields)

            self.send_response(200)
            self._send_cors()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "message": "Email sent successfully"}).encode("utf-8"))
        except Exception as exc:
            self.send_response(500)
            self._send_cors()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False).encode("utf-8"))


def test_smtp():
    cfg = load_env()
    user = cfg.get("GMAIL_USER", "")
    password = cfg.get("GMAIL_APP_PASSWORD", "")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as smtp:
        smtp.login(user, password)
    print(f"Gmail SMTP login OK for {user}!")


def main():
    parser = argparse.ArgumentParser(description="Up-Skill Academy Web & Gmail SMTP Server")
    parser.add_argument("--test", action="store_true", help="Test Gmail SMTP authentication and exit")
    args = parser.parse_args()

    if args.test:
        test_smtp()
        return

    cfg = load_env()
    port = int(cfg.get("PORT", 8080))
    httpd = ThreadingHTTPServer(("0.0.0.0", port), UpSkillHandler)
    print(f"Up-Skill Academy Server running at http://localhost:{port}")
    print(f"Gmail SMTP configured for: {cfg.get('GMAIL_USER')} -> {cfg.get('MAIL_TO')}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")


if __name__ == "__main__":
    main()
