from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag_text import ingest_pdf, retrieve_text
from image_qa import answer_from_image
import shutil
import os

app = FastAPI(title="Multimodal Domain QA System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("data", exist_ok=True)
os.makedirs("uploaded_images", exist_ok=True)

class Question(BaseModel):
    question: str

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed for this endpoint"
        )

    path = os.path.join("data", file.filename)

    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    ingest_pdf(path)
    return {"message": "PDF document uploaded and indexed successfully"}

@app.post("/ask")
async def ask(q: Question):
    return retrieve_text(q.question)

@app.post("/ask-image")
async def ask_image(
    image: UploadFile = File(...),
    question: str = Form(...)
):
    if not image.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Only image files are allowed for this endpoint"
        )

    image_path = os.path.join("uploaded_images", image.filename)

    with open(image_path, "wb") as f:
        shutil.copyfileobj(image.file, f)

    return answer_from_image(image_path, question)
