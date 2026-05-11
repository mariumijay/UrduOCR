from fastapi import APIRouter, UploadFile, File, Form
from app.services.ocr_service import OCRService
from app.services.preprocessing import PreprocessingService
from app.utils.file_handler import FileHandler
from app.models.schemas import OCREngine, OCRResponse

router  = APIRouter(prefix='/ocr', tags=['OCR'])
ocr_svc = OCRService()
pre_svc = PreprocessingService()
fh      = FileHandler()

@router.post('/extract', response_model=OCRResponse)
async def extract_text(
    file:   UploadFile = File(...),
    engine: OCREngine  = Form(OCREngine.AUTO),
    preprocess: bool   = Form(True),
):
    # Save upload
    paths = await fh.save_upload(file)  # returns list of image paths
    results = []
    for path in paths:
        clean = pre_svc.run(path) if preprocess else path
        result = await ocr_svc.process(clean, engine)
        results.append(result)
    # Merge multi-page results
    return fh.merge_results(results)
