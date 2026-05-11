from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import ocr, documents, health

app = FastAPI(
    title='Urdu OCR API',
    description='Phase 1 Prototype — API-Based Urdu OCR',
    version='1.0.0'
)

app.add_middleware(CORSMiddleware, allow_origins=['*'],
    allow_methods=['*'], allow_headers=['*'])

app.include_router(health.router)
app.include_router(ocr.router,       prefix='/api/v1')
app.include_router(documents.router, prefix='/api/v1')
