"""Authenticated PDF exports. Only a native picker can set the destination."""
import json
import os
from pathlib import Path
import re
import secrets

import pymupdf as pdf


def choose_folder():
    import pythoncom
    from win32com.shell import shell, shellcon

    pythoncom.CoInitialize()
    try:
        owner = int(os.environ.get("PDF_EDITOR_HWND", "0"))
        # BIF_NEWDIALOGSTYLE supports creating a folder and resizing the picker.
        flags = shellcon.BIF_RETURNONLYFSDIRS | shellcon.BIF_EDITBOX | 0x40
        result = shell.SHBrowseForFolder(owner, None, "选择无密码副本的输出文件夹", flags)
        if result and result[0] is not None:
            return Path(shell.SHGetPathFromIDListW(result[0]))
    finally:
        pythoncom.CoUninitialize()


def save_new(folder, name, data):
    # Keep the path local to the selected directory, including on Windows.
    if not isinstance(name, str) or not name.lower().endswith(".pdf"):
        raise ValueError("Invalid filename")
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name[:-4])[:100].strip(" .") or "PDF"
    if getattr(os.path, "isreserved", lambda _: False)(stem):
        stem = "_" + stem
    for i in range(1, 10001):
        suffix = "" if i == 1 else f" ({i})"
        target = folder / f"{stem}-无密码{suffix}.pdf"
        try:
            stream = target.open("xb")
        except FileExistsError:
            continue
        try:
            with stream:
                stream.write(data)
        except OSError:
            target.unlink(missing_ok=True)
            raise
        return target.name
    raise FileExistsError("Too many copies")


# A reader password must never be used to override owner restrictions.
FULL_ACCESS = (pdf.PDF_PERM_PRINT | pdf.PDF_PERM_MODIFY | pdf.PDF_PERM_COPY |
               pdf.PDF_PERM_ANNOTATE | pdf.PDF_PERM_FORM | pdf.PDF_PERM_ACCESSIBILITY |
               pdf.PDF_PERM_ASSEMBLE | pdf.PDF_PERM_PRINT_HQ)


class BatchPDF:
    def __init__(self, picker=choose_folder):
        self.pick = picker
        self.folder = None
        self.ticket = None

    def handle(self, action, body):
        # Do not log or reflect exception text, PDF content or submitted passwords.
        try:
            if action == "batch-folder":
                folder = self.pick()
                if folder is None:
                    return {"state": "cancelled"}
                self.folder = folder
                self.ticket = secrets.token_hex(16)
                return {"state": "selected", "path": str(folder), "ticket": self.ticket}
            if action == "batch-probe":
                return self.process(body)
            if action == "batch-export":
                end = body.find(b"\n", 0, 8192)
                if end < 0:
                    return {"state": "invalid"}
                meta = json.loads(body[:end])
                if not self.ticket or meta.get("ticket") != self.ticket:
                    return {"state": "destination"}
                return self.process(body[end+1:], meta)
        except OSError:
            return {"state": "writeError"}
        except Exception:
            return {"state": "invalid"}
        return {"state": "invalid"}

    def process(self, source, meta=None):
        if b"%PDF-" not in source[:1024]:
            return {"state": "invalid"}
        with pdf.open(stream=source, filetype="pdf") as doc:
            if not doc.is_pdf or not doc.page_count:
                return {"state": "invalid"}
            if not doc.needs_pass:
                return {"state": "skipped"}
            if meta is None:
                return {"state": "locked"}
            password = meta.get("password")
            if not isinstance(password, str) or not password or "\0" in password:
                return {"state": "wrong"}
            auth = doc.authenticate(password)
            if not auth:
                return {"state": "wrong"}
            if not (auth & 4) and doc.permissions & FULL_ACCESS != FULL_ACCESS:
                return {"state": "owner"}
            data = doc.tobytes(encryption=pdf.PDF_ENCRYPT_NONE)
            with pdf.open(stream=data, filetype="pdf") as result:
                if result.needs_pass or result.page_count != doc.page_count:
                    return {"state": "invalid"}
            name = save_new(self.folder, meta["name"], data)
            return {"state": "saved", "name": name}
