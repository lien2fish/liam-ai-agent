"""本機驗收，所有 SMTP 連線均攔截。"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import daily_digest, digest_mail
else:
    import daily_digest
    import digest_mail

deliver = digest_mail.deliver


class DigestTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, DIGEST_DIR=tmp.name, DIGEST_MODE="1",
                         GMAIL_USER="test@example.invalid", GMAIL_APP_PASSWORD="fake")
        env.start()
        self.addCleanup(env.stop)
        mock = patch("smtplib.SMTP_SSL")
        self.connect = mock.start()
        self.addCleanup(mock.stop)
        self.send = self.connect.return_value.__enter__.return_value.send_message
        self.send.return_value = {}

    def pending(self):
        return list((self.root / "pending").glob("*/*.json"))

    def test_off(self):
        for value in ("0", "", "true"):
            os.environ["DIGEST_MODE"] = value
            deliver("a", "原主旨", None, text="一般信")
        self.assertEqual(self.send.call_count, 3)
        self.assertEqual(self.send.call_args.args[0]["Subject"], "原主旨")
        self.assertFalse(self.pending())

    def test_urgent(self):
        deliver("token", "🔴", "測試", urgent=True)
        self.send.assert_called_once()
        self.assertFalse(self.pending())

    def test_token_alert(self):
        if __package__:
            from . import token_expiry_check as token
        else:
            import token_expiry_check as token
        with patch.object(token, "GMAIL_PW", "fake"), patch.object(token, "ADDR", "test@example.invalid"):
            token.send_mail([], ["測試剩 7 天"])
            self.connect.assert_not_called()
            token.send_mail(["測試失效"], [])
        self.send.assert_called_once()
        self.assertTrue(self.send.call_args.args[0]["Subject"].startswith("🔴"))
        self.assertEqual(len(self.pending()), 1)

    def test_missing_attachment(self):
        pdf = self.root / "test.pdf"
        pdf.write_bytes(b"mock")
        deliver("a", "測試", "內容", attachments=[pdf])
        path = self.pending()[0]
        path.with_name(json.loads(path.read_text())["attachments"][0]).rename(self.root / "missing")
        with self.assertRaises(ValueError):
            daily_digest.main()
        self.connect.assert_not_called()
        self.assertTrue(path.exists())

    def test_queue(self):
        deliver("a", "原主旨", "<b>內容</b>")
        item = json.loads(self.pending()[0].read_text())
        self.assertEqual(item["html"], "<b>內容</b>")
        self.assertEqual(item["section"], "系統")
        self.connect.assert_not_called()

    def test_order(self):
        for n, section in enumerate(reversed(digest_mail.SECTIONS)):
            deliver(str(n), "<測試>", None, text="甲 & 乙", section=section)
        deliver("extra", "第二項", "<b>保留</b>", section="炘和")
        self.assertEqual(daily_digest.main(), 7)
        self.send.assert_called_once()
        html = self.send.call_args.args[0].get_content()
        pos = [html.index(f"<h2>{s}</h2>") for s in digest_mail.SECTIONS]
        self.assertEqual(pos, sorted(pos))
        for snippet in ("炘和</th><td>2", "&lt;測試&gt;", "甲 &amp; 乙", "<b>保留</b>"):
            self.assertIn(snippet, html)

    def test_cross_day_attachments(self):
        pdf = self.root / "測試.pdf"
        for n in range(2):
            pdf.write_bytes(bytes([n]))
            deliver("report", "報告", "測試", attachments=[pdf])
            if n == 0:
                folder = self.pending()[0].parent
                folder.rename(folder.with_name("2000-01-01"))
        self.assertEqual(daily_digest.main(), 2)
        parts = list(self.send.call_args.args[0].iter_attachments())
        self.assertEqual([p.get_payload(decode=True) for p in parts], [bytes([0]), bytes([1])])
        self.assertEqual([p.get_filename() for p in parts], ["測試.pdf"] * 2)
        self.assertEqual(len(list((self.root / "sent").glob("*/*"))), 4)
        self.assertEqual(daily_digest.main(), 0)
        self.send.assert_called_once()

    def test_failure(self):
        pdf = self.root / "test.pdf"
        pdf.write_bytes(b"mock")
        deliver("a", "測試", "內容", attachments=[pdf])
        self.send.side_effect = OSError("模擬斷線")
        with self.assertRaises(OSError):
            daily_digest.main()
        self.assertEqual(len(list((self.root / "pending").glob("*/*"))), 2)
        self.assertFalse(list((self.root / "sent").glob("*/*")))

    def test_empty(self):
        self.assertEqual(daily_digest.main(), 0)
        self.connect.assert_not_called()

    def test_collision(self):
        now = digest_mail.datetime.now(digest_mail.TW)
        with patch.object(digest_mail, "datetime") as clock:
            clock.now.return_value = now
            for i in range(2):
                deliver("same", str(i), "測試")
        self.assertEqual(len(self.pending()), 2)


if __name__ == "__main__":
    unittest.main()
