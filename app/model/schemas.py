# app/models/schemas.py
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from enum import Enum

class OCREngine(str, Enum):
    PADDLE  = 'paddle'
    GOOGLE  = 'google'
    AUTO    = 'auto'       # tries both, picks best confidence

class TextBlock(BaseModel):
    text: str
    confidence: float
    bbox: List[int]        # [x1,y1,x2,y2]
    block_type: str        # 'paragraph' | 'heading' | 'table_cell'
    language: str          # 'urdu' | 'english' | 'mixed'
class TableData(BaseModel):
    rows: int
    cols: int
    cells: List[List[str]] # rows x cols grid

class OCRResponse(BaseModel):
    document_id: str
    document_type: str
    language: str
    engine_used: str
    text_blocks: List[TextBlock]
    tables: List[TableData]
    full_text: str
    confidence_avg: float
    metadata: Dict[str, Any]
