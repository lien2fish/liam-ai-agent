"""通知共用出口。待寄檔只落在指定目錄或 Actions 暫存區。"""
import json
import mimetypes
import os
import re
import smtplib
import ssl
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email.utils import parseaddr
from pathlib import Path
from uuid import uuid4

TW = timezone(timedelta(hours=8))
SECTIONS = ("炘和", "保險", "頻道", "股市", "週報", "系統")


def digest_dir():
    path = os.getenv("DIGEST_DIR")
    if not path and os.getenv("RUNNER_TEMP"):
        path = str(Path(os.environ["RUNNER_TEMP"]) / "digest")
    if not path or not Path(path).is_absolute():
        raise ValueError("請指定 DIGEST_DIR 絕對路徑")
    return Path(path)


def deliver(source, subject, html, text=None, attachments=None, urgent=False,
            section=None, *, sender=None):
    """sender 保留各通知原來的寄件顯示名稱。"""
    files = [Path(p) for p in attachments or ()]
    if urgent or os.getenv("DIGEST_MODE") != "1":
        sender = sender or os.getenv("GMAIL_USER") or "lien2fish@gmail.com"
        account = parseaddr(sender)[1]
        msg = EmailMessage()
        msg["From"], msg["To"], msg["Subject"] = sender, account, subject
        if text is not None:
            msg.set_content(text)
        if html is not None:
            if text is None:
                msg.set_content(html, subtype="html")
            else:
                msg.add_alternative(html, subtype="html")
        for path in files:
            display_name = re.sub(r"^attachment-[0-9a-f]{32}-", "", path.name) if source == "daily_digest" else path.name
            mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            major, minor = mime.split("/", 1)
            msg.add_attachment(path.read_bytes(), maintype=major, subtype=minor, filename=display_name)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60) as smtp:
            smtp.login(account, os.environ["GMAIL_APP_PASSWORD"])
            if smtp.send_message(msg):
                raise RuntimeError("SMTP 拒收")
        return

    section = section or "系統"
    if not re.fullmatch(r"[\w-]+", source) or section not in SECTIONS:
        raise ValueError("通知來源或分組錯誤")
    now = datetime.now(TW)
    folder = digest_dir() / "pending" / now.date().isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{source}-{now:%H%M%S}"
    if (folder / f"{stem}.json").exists():
        stem += "-" + uuid4().hex
    names = []
    for path in files:
        name = f"attachment-{uuid4().hex}-{path.name}"
        with (folder / name).open("xb") as out:
            out.write(path.read_bytes())
        names.append(name)
    item = dict(source=source, section=section, subject=subject, html=html,
                text=text, attachments=names, created=now.isoformat())
    with (folder / f"{stem}.json").open("x", encoding="utf-8") as out:
        json.dump(item, out, ensure_ascii=False)
