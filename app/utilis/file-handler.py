import fitz  # pip install PyMuPDF
from pathlib import Path
from fastapi import UploadFile
from app.config import settings
import shutil, uuid

class FileHandler:
    async def save_upload(self, file: UploadFile) -> list[str]:
        doc_id   = str(uuid.uuid4())[:8]
        save_dir = settings.upload_dir / doc_id
        save_dir.mkdir(parents=True, exist_ok=True)
        dest = save_dir / file.filename
        with open(dest, 'wb') as f:
            shutil.copyfileobj(file.file, f)

        if file.filename.lower().endswith('.pdf'):
            return self._pdf_to_images(dest, save_dir)
        return [str(dest)]

    def _pdf_to_images(self, pdf_path, out_dir) -> list[str]:
        doc   = fitz.open(str(pdf_path))
        paths = []
        for i, page in enumerate(doc):
            mat  = fitz.Matrix(300/72, 300/72)  # 300 DPI
            pix  = page.get_pixmap(matrix=mat)
            path = str(out_dir / f'page_{i+1:03d}.png')
            pix.save(path)
            paths.append(path)
        doc.close()
        return paths
