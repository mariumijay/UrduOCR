import cv2, numpy as np
from app.models.schemas import TextBlock, TableData

class LayoutAnalyzer:

    def detect_tables(self, image_path: str,
                      blocks: list[TextBlock]) -> list[TableData]:
        img  = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        _, thresh = cv2.threshold(img, 180, 255, cv2.THRESH_BINARY_INV)

        # Detect horizontal & vertical lines
        h_kern = cv2.getStructuringElement(cv2.MORPH_RECT, (40,1))
        v_kern = cv2.getStructuringElement(cv2.MORPH_RECT, (1,40))
        h_lines = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, h_kern)
        v_lines = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, v_kern)
        grid    = cv2.add(h_lines, v_lines)

        contours, _ = cv2.findContours(grid, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
        tables = []
        for cnt in contours:
            x,y,w,h = cv2.boundingRect(cnt)
            if w < 100 or h < 50: continue
            cells = self._extract_cells(blocks, x,y,x+w,y+h)
            if cells:
                tables.append(TableData(rows=len(cells),
                    cols=max(len(r) for r in cells), cells=cells))
        return tables

    def _extract_cells(self, blocks, x1,y1,x2,y2):
        in_table = [b for b in blocks
                    if x1<=b.bbox[0]<=x2 and y1<=b.bbox[1]<=y2]
        if not in_table: return []
        # Sort by row (y), then col (x)
        in_table.sort(key=lambda b: (b.bbox[1]//40, b.bbox[0]))
        # Group into rows by y proximity
        rows, current_row, last_y = [], [], -999
        for b in in_table:
            if abs(b.bbox[1] - last_y) > 30:
                if current_row: rows.append([c.text for c in current_row])
                current_row = [b]
            else:
                current_row.append(b)
            last_y = b.bbox[1]
        if current_row: rows.append([c.text for c in current_row])
        return rows

    def sort_rtl_reading_order(self, blocks: list[TextBlock]):
        '''Sort blocks for RTL reading: top-to-bottom, right-to-left.'''
        return sorted(blocks, key=lambda b: (b.bbox[1]//60, -b.bbox[0]))
