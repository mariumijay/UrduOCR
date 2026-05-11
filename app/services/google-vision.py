from google.cloud import vision
from app.models.schemas import TextBlock
import unicodedata

class GoogleVisionService:
    def __init__(self):
        self._client = vision.ImageAnnotatorClient()

    def extract(self, image_bytes: bytes) -> list[TextBlock]:
        image   = vision.Image(content=image_bytes)
        feature = vision.Feature(
            type_=vision.Feature.Type.DOCUMENT_TEXT_DETECTION)
        response = self._client.annotate_image(
            {'image': image, 'features': [feature]})

        blocks = []
        for page in response.full_text_annotation.pages:
            for block in page.blocks:
                text = ' '.join(
                    word.symbols[0].text
                    for para in block.paragraphs
                    for word in para.words
                    for symbol in word.symbols
                )
                text = unicodedata.normalize('NFKC', text)
                v = block.bounding_box.vertices
                bbox = [v[0].x,v[0].y,v[2].x,v[2].y]
                conf = block.confidence
                blocks.append(TextBlock(
                    text=text, confidence=round(conf,3),
                    bbox=bbox, block_type='paragraph',
                    language='urdu'))
        return blocks
