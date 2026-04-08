import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3"
OLLAMA_FORMAT_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "email": {"type": "string"},
        "phone": {"type": "string"},
        "skills": {"type": "array", "items": {"type": "string"}},
        "education": {"type": "array", "items": {"type": "string"}},
        "experience": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": [
        "name",
        "email",
        "phone",
        "skills",
        "education",
        "experience",
        "summary",
    ],
    "additionalProperties": False,
}
OLLAMA_OPTIONS = {
    "temperature": 0,
    "top_p": 0.9,
    "repeat_penalty": 1.05,
    "num_predict": 512,
}


def default_llm_payload() -> dict[str, Any]:
    return {
        "name": "",
        "email": "",
        "phone": "",
        "skills": [],
        "education": [],
        "experience": [],
        "summary": "",
    }


def build_prompt(resume_text: str) -> str:
    return (
        "You are a resume parsing assistant.\n"
        "Extract the following fields from the resume:\n"
        "name\n"
        "email\n"
        "phone\n"
        "skills\n"
        "education\n"
        "experience\n"
        "summary\n"
        "Return ONLY valid JSON.\n"
        "Do not add explanation.\n"
        "Do not add markdown.\n"
        "Do not add text outside JSON.\n"
        "Use empty strings or empty arrays when information is missing.\n"
        "For name, return the candidate's full personal name only.\n"
        "The name is usually at the top of the resume as the largest heading.\n"
        "Never return a city, state, country, address, company name, role, or section heading as the name.\n"
        "skills must be a flat array of distinct skill names.\n"
        "education must be an array of concise strings in the format "
        "'Degree | Institution | Year or Year Range'.\n"
        "experience must be an array of concise strings in the format "
        "'Title | Company | Duration | Key impact'.\n"
        "summary must be one short professional summary sentence.\n"
        "Resume:\n\n"
        f"{resume_text}"
    )


def strip_code_fences(value: str) -> str:
    text = value.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines:
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def extract_json_text(value: str) -> str:
    text = strip_code_fences(value)
    text = text.replace("\ufeff", "").strip()
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        return ""

    json_text = text[start : end + 1]
    return (
        json_text.replace("“", '"')
        .replace("”", '"')
        .replace("’", "'")
        .replace(",}", "}")
        .replace(",]", "]")
    )


def normalize_output(payload: dict[str, Any]) -> dict[str, Any]:
    normalized = default_llm_payload()

    for key in normalized:
        value = payload.get(key, normalized[key])
        if key == "skills":
            if isinstance(value, list):
                normalized[key] = value
            elif isinstance(value, str) and value.strip():
                normalized[key] = [value.strip()]
            else:
                normalized[key] = []
        elif key in {"education", "experience"}:
            if isinstance(value, list):
                normalized[key] = value
            elif isinstance(value, dict):
                normalized[key] = [value]
            elif isinstance(value, str) and value.strip():
                normalized[key] = [value.strip()]
            else:
                normalized[key] = []
        else:
            normalized[key] = value.strip() if isinstance(value, str) else ""

    return normalized


def parse_with_phi(text: str) -> dict[str, Any]:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": build_prompt(text),
        "format": OLLAMA_FORMAT_SCHEMA,
        "stream": False,
        "options": OLLAMA_OPTIONS,
    }
    request = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            response_payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, OSError):
        return default_llm_payload()

    raw_output = response_payload.get("response", "")
    json_text = extract_json_text(raw_output)
    if not json_text:
        return default_llm_payload()

    try:
        parsed_payload = json.loads(json_text)
    except json.JSONDecodeError:
        return default_llm_payload()

    if not isinstance(parsed_payload, dict):
        return default_llm_payload()

    return normalize_output(parsed_payload)
