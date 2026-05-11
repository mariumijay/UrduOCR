import json, csv, io
from openpyxl import Workbook
from fpdf import FPDF
from pathlib import Path
from app.models.schemas import OCRResponse
from app.config import settings

class Exporters:

    def to_json(self, resp: OCRResponse, doc_id: str) -> str:
        path = settings.output_dir / f'{doc_id}.json'
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(resp.dict(), f, ensure_ascii=False, indent=2)
        return str(path)

    def to_csv(self, resp: OCRResponse, doc_id: str) -> str:
        path = settings.output_dir / f'{doc_id}.csv'
        with open(path, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['text','confidence','block_type','language'])
            for b in resp.text_blocks:
                w.writerow([b.text,b.confidence,b.block_type,b.language])
        return str(path)

    def to_excel(self, resp: OCRResponse, doc_id: str) -> str:
        path = settings.output_dir / f'{doc_id}.xlsx'
        wb = Workbook()
        ws = wb.active
        ws.title = 'Text Blocks'
        ws.append(['Text','Confidence','Type','Language'])
        for b in resp.text_blocks:
            ws.append([b.text, b.confidence, b.block_type, b.language])
        if resp.tables:
            wt = wb.create_sheet('Tables')
            for t in resp.tables:
                for row in t.cells: wt.append(row)
                wt.append([])  # blank row between tables
        wb.save(str(path))
        return str(path)

    def to_searchable_pdf(self, resp: OCRResponse, doc_id: str) -> str:
        path = settings.output_dir / f'{doc_id}_searchable.pdf'
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font('Helvetica', size=12)
        for b in resp.text_blocks:
            # RTL text: reverse words for PDF rendering
            line = ' '.join(reversed(b.text.split()))
            pdf.multi_cell(0, 8, txt=line)
        pdf.output(str(path))
        return str(path)
