import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from controller import DocumentController

app = FastAPI(title="AI Smart Organizer API", version="1.0.0")
controller = DocumentController()


class AnalyzeRequest(BaseModel):
    file_path: str


class AnalyzeResponse(BaseModel):
    categorie: str


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_file(request: AnalyzeRequest):
    if not os.path.isfile(request.file_path):
        raise HTTPException(status_code=404, detail="File not found")

    try:
        category = controller.process_file(request.file_path)
        return AnalyzeResponse(categorie=category)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
