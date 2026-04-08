# Resume Parser

A lightweight resume parsing web application built with only free and open-source tools.

## Tech Stack

- Frontend: React, Vite, Tailwind CSS, Axios
- Backend: FastAPI, Uvicorn, python-multipart, pdfplumber, python-docx, regex, spaCy
- File support: PDF and DOCX
- Output: structured JSON

## Project Structure

```text
resume-parser/
├── backend/
│   ├── extractor.py
│   ├── main.py
│   ├── parser.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   ├── main.jsx
│   │   ├── Result.jsx
│   │   └── Upload.jsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
└── README.md
```

## Features

- Drag-and-drop PDF and DOCX upload
- Accurate text extraction using `pdfplumber` and `python-docx`
- Lightweight field extraction for name, email, phone, skills, education, and experience
- Clean JSON response from `POST /parse-resume`
- Modular backend ready for later Ollama integration

## Installation

### Backend

```powershell
cd resume-parser\backend
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Frontend

```powershell
cd resume-parser\frontend
npm install
Copy-Item .env.example .env
```

## Run Commands

### Start backend

```powershell
cd resume-parser\backend
.venv\Scripts\activate
uvicorn main:app --reload
```

### Start frontend

```powershell
cd resume-parser\frontend
npm run dev
```

## One-Command Startup

From the project root:

```powershell
cd resume-parser
powershell -ExecutionPolicy Bypass -File .\start-dev.ps1
```

If you want the script to stop anything already using ports `8000` or `5173` and relaunch cleanly:

```powershell
cd resume-parser
powershell -ExecutionPolicy Bypass -File .\start-dev.ps1 -ForceRestart
```

To stop both tracked dev servers later:

```powershell
cd resume-parser
powershell -ExecutionPolicy Bypass -File .\stop-dev.ps1
```

## API

### Endpoint

```text
POST /parse-resume
```

### Response Format

```json
{
  "name": "",
  "email": "",
  "phone": "",
  "skills": [],
  "education": [],
  "experience": []
}
```

### Sample Response

```json
{
  "name": "Jane Doe",
  "email": "jane.doe@example.com",
  "phone": "+14155550123",
  "skills": ["Python", "FastAPI", "React", "SQL"],
  "education": [
    {
      "degree": "B.Tech in Computer Science",
      "institution": "ABC University",
      "year": "2019 - 2023",
      "raw": "B.Tech in Computer Science | ABC University | 2019 - 2023"
    }
  ],
  "experience": [
    {
      "title": "Software Engineer",
      "company": "Acme Labs",
      "duration": "2023 - Present",
      "details": [
        "Built internal APIs with FastAPI",
        "Improved parsing throughput for internal tools"
      ],
      "raw": "Software Engineer at Acme Labs | 2023 - Present | Built internal APIs with FastAPI | Improved parsing throughput for internal tools"
    }
  ]
}
```

## Test Example

### PowerShell

```powershell
Invoke-RestMethod `
  -Uri "http://localhost:8000/parse-resume" `
  -Method Post `
  -Form @{ file = Get-Item ".\sample-resume.pdf" }
```

### curl

```bash
curl -X POST "http://localhost:8000/parse-resume" \
  -H "accept: application/json" \
  -F "file=@sample-resume.pdf"
```

## Recommendations

- Add parser unit tests before Phase 2.
- Keep the current parser outputs stable so Ollama can enrich only `skills`, `education`, and `experience`.
- Add OCR later only for scanned resumes.
