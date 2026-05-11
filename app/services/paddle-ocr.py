# app/services/paddle_ocr.py
from paddleocr import PaddleOCR
from app.models.schemas import TextBlock
import numpy as np, unicodedata, logging

logger = logging.getLogger(__name__)

class PaddleOCRService:
    def __init__(self):
        # use_angle_cls handles rotated text
        self._ocr = PaddleOCR(use_angle_cls=True, lang='en',
                              show_log=False)

    def extract(self, image_path: str) -> list[TextBlock]:
        result = self._ocr.ocr(image_path, cls=True)
        blocks = []
        for line in result[0] or []:
            box, (text, conf) = line
            x_coords = [p[0] for p in box]
            y_coords = [p[1] for p in box]
            bbox = [int(min(x_coords)), int(min(y_coords)),
                    int(max(x_coords)), int(max(y_coords))]
            text = unicodedata.normalize('NFKC', text)
            blocks.append(TextBlock(
                text=text, confidence=round(conf, 3),
                bbox=bbox, block_type='paragraph',
                language=self._detect_lang(text)))
        return blocks

    def _detect_lang(self, text: str) -> str:
        urdu = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
        return 'urdu' if urdu > len(text)*0.5 else
               'mixed' if urdu > 0 else 'english'
