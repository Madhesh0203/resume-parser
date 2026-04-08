from pathlib import Path
from typing import List

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from extractor import (
    clean_text,
    extract_docx,
    extract_docx_name_candidates,
    extract_pdf,
    extract_pdf_name_candidates,
)
from parser import build_json


class EducationItem(BaseModel):
    degree: str = ""
    institution: str = ""
    year: str = ""
    raw: str = ""


class ExperienceItem(BaseModel):
    title: str = ""
    company: str = ""
    duration: str = ""
    details: List[str] = Field(default_factory=list)
    raw: str = ""


class ProjectItem(BaseModel):
    title: str = ""
    year: str = ""
    details: List[str] = Field(default_factory=list)
    raw: str = ""


class ResumeResponse(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    skills: List[str] = Field(default_factory=list)
    education: List[EducationItem] = Field(default_factory=list)
    experience: List[ExperienceItem] = Field(default_factory=list)
    summary: str = ""
    projects: List[ProjectItem] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)

app = FastAPI(
    title="Resume Parser API",
    description="Lightweight resume parsing service using free and open-source tools only.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/parse-resume", response_model=ResumeResponse)
async def parse_resume(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="A file name is required.")

    extension = Path(file.filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Please upload a PDF or DOCX resume.",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        if extension == ".pdf":
            extracted_text = extract_pdf(file_bytes)
            name_candidates = extract_pdf_name_candidates(file_bytes)
        else:
            extracted_text = extract_docx(file_bytes)
            name_candidates = extract_docx_name_candidates(file_bytes)
    except Exception as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Failed to extract text from the uploaded resume: {exc}",
        ) from exc

    cleaned_text = clean_text(extracted_text)
    if not cleaned_text:
        raise HTTPException(
            status_code=422,
            detail="No readable text could be extracted from the uploaded resume.",
        )

    parsed_payload = build_json(
        cleaned_text,
        name_candidates=name_candidates,
    )
    return ResumeResponse.model_validate(parsed_payload)
