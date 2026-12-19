"""Run with the embedded Windows Python. Only generated test files are used."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from batch_pdf import BatchPDF, pdf


def sample(password=None, restricted=False):
    with pdf.open() as doc:
        doc.new_page().insert_text((50, 75), "Batch sample")
        doc.new_page()
        if password is None:
            return doc.tobytes()
        return doc.tobytes(encryption=pdf.PDF_ENCRYPT_AES_256, user_pw=password,
                           owner_pw="sample-owner", permissions=pdf.PDF_PERM_PRINT if restricted else -4)


class BatchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir="work")
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.task = BatchPDF(lambda: self.folder)
        self.ticket = self.task.handle("batch-folder", b"")["ticket"]

    def export(self, data, password, name="报告.pdf"):
        header = {"ticket": self.ticket, "password": password, "name": name}
        return self.task.handle("batch-export", json.dumps(header).encode() + b"\n" + data)

    def test_mixed(self):
        items = [sample(), sample("shared"), sample("", True), sample("different"), b"bad"]
        self.assertEqual([self.task.handle("batch-probe", d)["state"] for d in items],
                         ["skipped", "locked", "skipped", "locked", "invalid"])
        self.assertEqual([self.export(d, "shared")["state"] for d in items],
                         ["skipped", "saved", "skipped", "wrong", "invalid"])
        self.assertEqual(len(list(self.folder.iterdir())), 1)
        self.assertEqual(self.export(items[3], "different")["name"], "报告-无密码 (2).pdf")
        for output in self.folder.iterdir():
            with pdf.open(output) as doc:
                self.assertFalse(doc.needs_pass)
                self.assertFalse(doc.metadata["encryption"])
                self.assertEqual(len(doc), 2)
                self.assertIn("Batch sample", doc[0].get_text())

    def test_no_overwrite(self):
        data = sample("文档 123")
        original = self.folder / "报告.pdf"
        original.write_bytes(data)
        occupied = self.folder / "报告-无密码.pdf"
        occupied.write_bytes(b"existing")
        self.assertEqual(self.export(data, "文档 123")["name"], "报告-无密码 (2).pdf")
        self.assertEqual(original.read_bytes(), data)
        self.assertEqual(occupied.read_bytes(), b"existing")

    def test_permissions(self):
        data = sample("reader", True)
        self.assertEqual(self.export(data, "reader")["state"], "owner")
        self.assertEqual(self.export(data, "")["state"], "wrong")
        self.assertFalse(list(self.folder.iterdir()))
        self.assertEqual(self.export(data, "sample-owner")["state"], "saved")

    def test_folder_scope(self):
        data = sample("pass")
        result = self.export(data, "pass", "../a:b.pdf")
        self.assertEqual(Path(result["name"]).name, result["name"])
        self.assertTrue((self.folder / result["name"]).is_file())
        self.task.handle("batch-folder", b"")
        self.assertEqual(self.export(data, "pass")["state"], "destination")
        self.assertEqual(BatchPDF(lambda: None).handle("batch-folder", b"")["state"], "cancelled")


if __name__ == "__main__":
    unittest.main()
