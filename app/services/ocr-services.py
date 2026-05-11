from app.services.paddle_ocr     import PaddleOCRService
from app.services.google_vision  import GoogleVisionService
from app.models.schemas          import OCREngine, OCRResponse
from app.config                  import settings
import uuid, statistics

class OCRService:
    def __init__(self):
        self._paddle = PaddleOCRService()
        self._google = GoogleVisionService() if settings.google_vision_enabled else None

    async def process(self, image_path: str,
                      engine: OCREngine = OCREngine.AUTO) -> OCRResponse:

        if engine == OCREngine.PADDLE:
            blocks = self._paddle.extract(image_path)
        elif engine == OCREngine.GOOGLE:
            blocks = self._google.extract(open(image_path,'rb').read())
        else:  # AUTO — run both, pick higher avg confidence
            p_blocks = self._paddle.extract(image_path)
            g_blocks = self._google.extract(open(image_path,'rb').read()) if self._google else []
            p_conf = statistics.mean(b.confidence for b in p_blocks) if p_blocks else 0
            g_conf = statistics.mean(b.confidence for b in g_blocks) if g_blocks else 0
            blocks  = g_blocks if g_conf > p_conf else p_blocks
            engine  = OCREngine.GOOGLE if g_conf > p_conf else OCREngine.PADDLE
        avg_conf = round(statistics.mean(b.confidence for b in blocks), 3) if blocks else 0
        full_text = '\n'.join(b.text for b in blocks)

        return OCRResponse(
            document_id=str(uuid.uuid4()),
            document_type='generic', language='urdu',
            engine_used=engine.value, text_blocks=blocks,
            tables=[], full_text=full_text,
            confidence_avg=avg_conf, metadata={})
