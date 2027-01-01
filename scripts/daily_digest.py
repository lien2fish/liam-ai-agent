"""一次收齊所有日期的待寄通知。SMTP 成功後才歸檔。"""
import json
import re
from datetime import datetime
from html import escape

if __package__:
    from .digest_mail import SECTIONS, TW, deliver, digest_dir
else:
    from digest_mail import SECTIONS, TW, deliver, digest_dir


def main():
    root = digest_dir()
    today = datetime.now(TW).date().isoformat()
    groups = {section: [] for section in SECTIONS}
    files, attachments = [], []
    for path in sorted((root / "pending").glob("*/*.json")):
        if re.match(r"^attachment-[0-9a-f]{32}-", path.name):
            continue  # 附件也可能是 JSON
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("待寄檔路徑異常")
        item = json.loads(path.read_text(encoding="utf-8"))
        groups[item["section"]].append(item)
        files.append(path)
        for name in item["attachments"]:
            attachment = path.with_name(name)
            if attachment.is_symlink() or not attachment.is_file():
                raise ValueError("附件缺失或路徑異常")
            attachments.append(attachment)
    if not files:
        print("無待寄項目，略過寄送")
        return 0

    rows, content = [], []
    for section, items in groups.items():
        if not items:
            continue
        items.sort(key=lambda item: item.get("created", ""))
        titles = [escape(item["subject"]) for item in items]
        rows.append(f'<tr><th>{section}</th><td>{len(items)}</td><td>{"<br>".join(titles)}</td></tr>')
        content.append(f"<hr><h2>{section}</h2>")
        for title, item in zip(titles, items):
            body = item.get("html")
            if not body:
                body = '<pre style="white-space:pre-wrap">' + escape(item.get("text") or "") + "</pre>"
            match = re.search(r"<body\b[^>]*>(.*?)</body>", body, re.I | re.S)
            content.append(f"<h3>{title}</h3><div>{match[1] if match else body}</div>")
    subject = f"每日彙整｜{today}｜共 {len(files)} 項"
    html = (f"<h1>{subject}</h1><table cellpadding='6'><tr><th>分組</th><th>項數</th>"
            "<th>主旨</th></tr>" + "".join(rows) + "</table>" + "".join(content))
    sent = root / "sent" / today
    sent.mkdir(parents=True, exist_ok=True)
    paths = files + attachments
    targets = [sent / f"{p.parent.name}-{p.name}" for p in files] + [sent / p.name for p in attachments]
    if len(set(targets)) != len(paths) or any(p.exists() for p in targets):
        raise ValueError("歸檔檔名重複")
    deliver("daily_digest", subject, html, attachments=attachments, urgent=True)
    for path, target in zip(paths, targets):
        path.rename(target)
    print(f"彙整已寄出，共 {len(files)} 項、{len(attachments)} 個附件")
    return len(files)


if __name__ == "__main__":
    main()
