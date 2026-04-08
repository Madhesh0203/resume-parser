from functools import lru_cache
from typing import Any

import regex as re
import spacy


EMAIL_PATTERN = re.compile(r"(?i)\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b")
PHONE_PATTERN = re.compile(
    r"(?:(?:\+\d{1,3})[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{3,5}"
)
URL_PATTERN = re.compile(r"(?:https?://|www\.|linkedin\.com|github\.com)[^\s]+", re.IGNORECASE)
YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{2}\b")
YEAR_RANGE_PATTERN = re.compile(
    r"(?i)\b(?:19|20)\d{2}\s*(?:-|to|–)\s*(?:present|current|(?:19|20)\d{2})\b"
)
DATE_RANGE_PATTERN = re.compile(
    r"(?i)\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)?"
    r"[a-z]*\s*(?:19|20)\d{2}\s*(?:-|to|–)\s*"
    r"(?:present|current|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)?"
    r"[a-z]*\s*(?:19|20)\d{2})\b"
)

SECTION_ALIASES = {
    "skills": {
        "skills",
        "technical skills",
        "core competencies",
        "expertise",
        "tech stack",
        "technologies",
        "tools",
    },
    "education": {
        "education",
        "academic background",
        "academics",
        "qualifications",
        "education and certifications",
    },
    "experience": {
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "career history",
        "internship",
        "internship experience",
        "internships",
    },
    "summary": {
        "summary",
        "profile",
        "objective",
        "professional summary",
        "career objective",
        "about me",
        "about",
    },
    "projects": {
        "projects",
        "personal projects",
        "academic projects",
        "key projects",
    },
    "certifications": {
        "certifications",
        "certificates",
        "training",
        "courses",
        "professional development",
    },
    "leadership": {
        "leadership",
        "leadership / extracurricular",
        "extracurricular",
        "extracurricular activities",
        "activities",
        "volunteer experience",
    },
}

STOP_HEADINGS = {
    "summary",
    "profile",
    "objective",
    "projects",
    "certifications",
    "awards",
    "publications",
    "languages",
    "interests",
    "contact",
    "achievements",
    "volunteer experience",
    "internship",
    "internships",
    "leadership",
    "leadership / extracurricular",
    "extracurricular",
    "extracurricular activities",
    "personal projects",
    "academic projects",
    "training",
    "courses",
}

NAME_STOPWORDS = {
    "resume",
    "curriculum vitae",
    "cv",
    "profile",
    "summary",
    "objective",
}

ROLE_HINTS = {
    "engineer",
    "developer",
    "analyst",
    "manager",
    "tester",
    "scientist",
    "intern",
    "architect",
    "specialist",
    "consultant",
    "designer",
    "administrator",
    "student",
    "executive",
    "lead",
    "associate",
}

LOCATION_HINTS = {
    "india",
    "usa",
    "united states",
    "address",
    "street",
    "st",
    "road",
    "rd",
    "avenue",
    "ave",
    "lane",
    "ln",
    "nagar",
    "sector",
    "district",
    "state",
    "city",
    "postal",
    "zip",
    "linkedin",
    "github",
}

SKILL_CATALOG = {
    "python": "Python",
    "java": "Java",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "c": "C",
    "c++": "C++",
    "c#": "C#",
    "go": "Go",
    "ruby": "Ruby",
    "php": "PHP",
    "fastapi": "FastAPI",
    "flask": "Flask",
    "django": "Django",
    "react": "React",
    "vue": "Vue",
    "angular": "Angular",
    "next.js": "Next.js",
    "node.js": "Node.js",
    "tailwind": "Tailwind CSS",
    "bootstrap": "Bootstrap",
    "html": "HTML",
    "css": "CSS",
    "sql": "SQL",
    "mysql": "MySQL",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "sqlite": "SQLite",
    "redis": "Redis",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "scikit-learn": "scikit-learn",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "nlp": "NLP",
    "spacy": "spaCy",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "linux": "Linux",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "rest": "REST APIs",
    "graphql": "GraphQL",
    "excel": "Excel",
    "ms excel": "MS Excel",
    "power bi": "Power BI",
    "powerbi": "Power BI",
    "figma": "Figma",
    "adobe": "Adobe",
    "putty": "PuTTY",
    "winscp": "WinSCP",
    "tcp/ip": "TCP/IP",
    "osi": "OSI",
    "ux/ui": "UX/UI",
    "ux": "UX",
    "ui": "UI",
    "jupyter notebook": "Jupyter Notebook",
    "jupyter": "Jupyter Notebook",
    "vs code": "VS Code",
    "vscode": "VS Code",
    "matlab": "MATLAB",
    "mfcc": "MFCC",
    "lstm": "LSTM",
    "groq": "Groq",
    "flask": "Flask",
    "html/css": "HTML/CSS",
    "r": "R",
    "rust": "Rust",
    "swift": "Swift",
    "kotlin": "Kotlin",
    "scala": "Scala",
    "spring boot": "Spring Boot",
    "express.js": "Express.js",
    "express": "Express.js",
    "firebase": "Firebase",
    "tableau": "Tableau",
    "jira": "Jira",
    "jenkins": "Jenkins",
    "terraform": "Terraform",
    "ansible": "Ansible",
    "kafka": "Kafka",
    "rabbitmq": "RabbitMQ",
    "elasticsearch": "Elasticsearch",
    "postman": "Postman",
    "swagger": "Swagger",
}

DEGREE_KEYWORDS = (
    "b.tech",
    "m.tech",
    "b.e",
    "m.e",
    "b.sc",
    "m.sc",
    "bca",
    "mca",
    "bachelor",
    "master",
    "phd",
    "doctorate",
    "mba",
    "degree",
    "diploma",
)

INSTITUTION_KEYWORDS = (
    "university",
    "college",
    "institute",
    "school",
    "academy",
)


@lru_cache(maxsize=1)
def get_nlp():
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        return spacy.blank("en")


def canonicalize(line: str) -> str:
    return re.sub(r"[^a-z0-9#+. ]+", "", line.lower()).strip()


def clean_bullet(line: str) -> str:
    return re.sub(r"^[\-\*\u2022\u25cf\u25aa]+\s*", "", line).strip()


def is_heading(line: str) -> bool:
    normalized = canonicalize(line)
    all_headings = set().union(*SECTION_ALIASES.values(), STOP_HEADINGS)
    if normalized in all_headings:
        return True

    words = normalized.split()
    return bool(
        normalized
        and len(words) <= 5
        and line == line.upper()
        and not YEAR_PATTERN.search(line)
    )


def extract_section_lines(text: str, section_name: str) -> list[str]:
    aliases = SECTION_ALIASES.get(section_name, set())
    lines = [line.rstrip() for line in text.splitlines()]
    in_section = False
    collected: list[str] = []

    for line in lines:
        stripped = line.strip()
        normalized = canonicalize(stripped)

        if normalized in aliases:
            in_section = True
            continue

        if in_section and stripped and is_heading(stripped):
            break

        if in_section:
            collected.append(stripped)

    return collected


def group_lines(lines: list[str]) -> list[list[str]]:
    groups: list[list[str]] = []
    current: list[str] = []

    for line in lines:
        stripped = clean_bullet(line)
        if not stripped:
            if current:
                groups.append(current)
                current = []
            continue
        current.append(stripped)

    if current:
        groups.append(current)

    return groups


def extract_email(text: str) -> str:
    match = EMAIL_PATTERN.search(text)
    return match.group(0).lower() if match else ""


def normalize_phone(phone_value: str) -> str:
    trimmed = phone_value.strip()
    digits = re.sub(r"[^\d+]", "", trimmed)
    digits = re.sub(r"(?<!^)\+", "", digits)

    if digits.startswith("00"):
        digits = f"+{digits[2:]}"

    pure_digits = re.sub(r"\D", "", digits)
    digit_count = len(pure_digits)

    # Accept 10-digit local numbers or 12-13 digit with country code (+91 etc.)
    if digit_count == 10:
        return pure_digits
    if 12 <= digit_count <= 13 and digits.startswith("+"):
        return digits
    # Also accept 11 digits starting with country code like +1
    if digit_count == 11 and digits.startswith("+"):
        return digits
    return ""


def extract_phone(text: str) -> str:
    # Strip URLs and email addresses first to avoid pulling digits from them
    cleaned = URL_PATTERN.sub(" ", text)
    cleaned = EMAIL_PATTERN.sub(" ", cleaned)
    # Only search in the first ~500 chars (header area of a resume)
    header = cleaned[:500]
    for match in PHONE_PATTERN.finditer(header):
        candidate = normalize_phone(match.group(0))
        if candidate:
            return candidate
    # Fallback: search full text
    for match in PHONE_PATTERN.finditer(cleaned):
        candidate = normalize_phone(match.group(0))
        if candidate:
            return candidate
    return ""



def is_probable_name(line: str) -> bool:
    stripped = line.strip()
    if not stripped or len(stripped.split()) < 2 or len(stripped.split()) > 4:
        return False
    if EMAIL_PATTERN.search(stripped) or PHONE_PATTERN.search(stripped):
        return False
    if re.search(r"\d", stripped):
        return False
    if canonicalize(stripped) in STOP_HEADINGS:
        return False
    lowered = stripped.lower()
    if lowered in NAME_STOPWORDS:
        return False
    if any(token in lowered.split() for token in ROLE_HINTS):
        return False
    if looks_like_location_or_noise(stripped):
        return False
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z .'-]+", stripped))


def looks_like_location_or_noise(value: str) -> bool:
    text = value.strip()
    lowered = text.lower()
    if not text:
        return True
    if EMAIL_PATTERN.search(text) or PHONE_PATTERN.search(text):
        return True
    if any(marker in lowered for marker in ("http://", "https://", "www.", "@")):
        return True
    if any(hint in lowered for hint in LOCATION_HINTS):
        return True
    if "," in text:
        return True
    if re.search(r"\b\d{5,6}\b", text):
        return True
    return False


def normalize_name_output(value: str) -> str:
    text = normalize_text_value(value)
    return text.title() if text.isupper() else text


def score_name_candidate(candidate: str, position: int, emphasized: bool, nlp) -> int:
    text = candidate.strip()
    if not is_probable_name(text):
        return -100

    lowered = text.lower()
    score = 0
    word_count = len(text.split())

    if emphasized:
        score += 40
    score += max(0, 18 - position * 3)
    if 2 <= word_count <= 3:
        score += 15
    if text.istitle() or text.isupper():
        score += 8
    if lowered in NAME_STOPWORDS:
        score -= 50

    doc = nlp(text)
    for entity in getattr(doc, "ents", []):
        if entity.label_ == "PERSON" and entity.text.strip().lower() == lowered:
            score += 30
        if entity.label_ in {"GPE", "LOC", "FAC"} and entity.text.strip().lower() == lowered:
            score -= 60

    return score


def extract_name(text: str, header_candidates: list[str] | None = None) -> tuple[str, int]:
    top_lines = [line.strip() for line in text.splitlines() if line.strip()][:12]
    header_candidates = header_candidates or []
    nlp = get_nlp()

    combined_candidates: list[tuple[str, bool]] = []
    seen: set[str] = set()

    for candidate in header_candidates + top_lines[:8]:
        cleaned = candidate.strip()
        lowered = cleaned.lower()
        if not cleaned or lowered in seen:
            continue
        seen.add(lowered)
        combined_candidates.append((cleaned, candidate in header_candidates))

    scored_candidates = [
        (score_name_candidate(candidate, index, emphasized, nlp), candidate)
        for index, (candidate, emphasized) in enumerate(combined_candidates)
    ]
    scored_candidates.sort(key=lambda item: item[0], reverse=True)

    if scored_candidates and scored_candidates[0][0] >= 30:
        return normalize_name_output(scored_candidates[0][1]), scored_candidates[0][0]

    header_text = "\n".join(top_lines)
    nlp = get_nlp()
    doc = nlp(header_text)

    for entity in getattr(doc, "ents", []):
        if entity.label_ == "PERSON" and is_probable_name(entity.text):
            return normalize_name_output(entity.text), 25

    for line in top_lines[:6]:
        if is_probable_name(line):
            candidate = normalize_name_output(line)
            return candidate, 20

    return "", 0


SKILL_CATEGORY_LABELS = {
    "languages", "libraries", "tools", "web tech", "editors and os",
    "networking", "databases", "frameworks", "devops", "cloud",
    "operating systems", "editors", "other", "misc", "soft skills",
    "technical", "professional", "additional", "relevant",
}


def normalize_skill(token: str) -> str:
    token = clean_bullet(token)
    token = re.sub(r"\s+", " ", token).strip(" ,;|:")
    lowered = token.lower()

    # Skip category labels
    if lowered in SKILL_CATEGORY_LABELS:
        return ""

    if lowered in SKILL_CATALOG:
        return SKILL_CATALOG[lowered]

    if (
        1 < len(token) <= 40
        and len(token.split()) <= 4
        and not re.search(r"\d{4,}", token)
        and lowered not in {"skills", "tools", "technologies", "frameworks"}
    ):
        return token
    return ""


def extract_skills(text: str) -> list[str]:
    section_lines = extract_section_lines(text, "skills")
    discovered: list[str] = []
    seen: set[str] = set()

    def add_skill(skill_value: str):
        if skill_value and skill_value.lower() not in seen:
            seen.add(skill_value.lower())
            discovered.append(skill_value)

    for line in section_lines:
        # Handle middot (·), bullet, tab, pipe, comma, semicolon delimiters
        for chunk in re.split(r"[,\|;\t\u00b7\u2022]+", line):
            add_skill(normalize_skill(chunk))

    normalized_text = text.lower()
    for key, label in SKILL_CATALOG.items():
        if re.search(rf"(?<!\w){re.escape(key)}(?!\w)", normalized_text):
            add_skill(label)

    return discovered[:50]


def extract_summary(text: str) -> str:
    """Extract the summary/profile/objective section text."""
    section_lines = extract_section_lines(text, "summary")
    # Filter out empty lines and join
    content = [line.strip() for line in section_lines if line.strip()]
    if content:
        return " ".join(content)

    # Fallback: look for a summary-like paragraph before any section heading
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    # Skip the first few header lines (name, contact info)
    for i, line in enumerate(lines[2:8], start=2):
        lowered = line.lower()
        if (
            len(line.split()) > 8
            and not EMAIL_PATTERN.search(line)
            and not PHONE_PATTERN.search(line)
            and not any(kw in lowered for kw in ("http", "www.", "linkedin", "github"))
        ):
            return line
    return ""


def extract_projects(text: str) -> list[dict]:
    """Extract project entries from the Projects section."""
    raw_lines = extract_section_lines(text, "projects")
    entries = []
    current_title = ""
    current_year = ""
    current_details: list[str] = []

    for raw_line in raw_lines:
        stripped = clean_bullet(raw_line)
        if not stripped:
            if current_title:
                entries.append({
                    "title": current_title,
                    "year": current_year,
                    "details": current_details[:6],
                    "raw": f"{current_title} | {current_year}" if current_year else current_title,
                })
                current_title = ""
                current_year = ""
                current_details = []
            continue

        # Detect bullet lines: original line starts with bullet char, or
        # the cleaned version differs (bullet was stripped), or line is very long
        is_bullet = (
            stripped != raw_line.strip()  # bullet was stripped
            or len(stripped.split()) > 15  # too long to be a title
        )

        if is_bullet and current_title:
            current_details.append(stripped)
        else:
            # Save any previous project
            if current_title:
                entries.append({
                    "title": current_title,
                    "year": current_year,
                    "details": current_details[:6],
                    "raw": f"{current_title} | {current_year}" if current_year else current_title,
                })
            current_title = stripped
            current_year = extract_year_text(stripped)
            current_details = []

    if current_title:
        entries.append({
            "title": current_title,
            "year": current_year,
            "details": current_details[:6],
            "raw": f"{current_title} | {current_year}" if current_year else current_title,
        })

    return entries[:10]


def extract_certifications(text: str) -> list[str]:
    """Extract certification entries."""
    lines = extract_section_lines(text, "certifications")
    certs: list[str] = []
    for line in lines:
        stripped = clean_bullet(line).strip()
        if stripped and len(stripped) > 5:
            certs.append(stripped)
    return certs[:10]


def extract_year_text(value: str) -> str:
    range_match = YEAR_RANGE_PATTERN.search(value) or DATE_RANGE_PATTERN.search(value)
    if range_match:
        return range_match.group(0)
    years = YEAR_PATTERN.findall(value)
    if len(years) >= 2:
        return f"{years[0]} - {years[-1]}"
    if years:
        return years[0]
    return ""


def parse_education_group(group: list[str]) -> dict | None:
    raw = " | ".join(group)
    degree = next(
        (line for line in group if any(keyword in line.lower() for keyword in DEGREE_KEYWORDS)),
        "",
    )
    institution = next(
        (
            line
            for line in group
            if any(keyword in line.lower() for keyword in INSTITUTION_KEYWORDS)
        ),
        "",
    )
    year = extract_year_text(raw)

    if not any([degree, institution, year]):
        return None

    return {
        "degree": degree,
        "institution": institution,
        "year": year,
        "raw": raw,
    }


def extract_education(text: str) -> list[dict]:
    lines = extract_section_lines(text, "education")
    entries = [parse_education_group(group) for group in group_lines(lines)]
    parsed = [entry for entry in entries if entry]

    if parsed:
        return parsed[:10]

    fallback = []
    seen_raw = set()
    all_lines = [line.strip() for line in text.splitlines() if line.strip()]

    for index, line in enumerate(all_lines):
        if any(keyword in line.lower() for keyword in DEGREE_KEYWORDS):
            context = [line]
            if index + 1 < len(all_lines):
                context.append(all_lines[index + 1])
            entry = parse_education_group(context)
            if entry and entry["raw"] not in seen_raw:
                seen_raw.add(entry["raw"])
                fallback.append(entry)

    return fallback[:10]


def split_title_and_company(line: str) -> tuple[str, str]:
    lowered = line.lower()
    if " at " in lowered:
        left, right = re.split(r"(?i)\s+at\s+", line, maxsplit=1)
        return left.strip(), right.strip()

    for separator in (" | ", " - ", " – ", " @ "):
        if separator in line:
            left, right = line.split(separator, 1)
            return left.strip(), right.strip()

    return line.strip(), ""


def parse_experience_group(group: list[str]) -> dict | None:
    if not group:
        return None

    header = group[0]
    title, company = split_title_and_company(header)
    duration = next((extract_year_text(line) for line in group if extract_year_text(line)), "")
    details = [line for line in group[1:] if line != duration]

    if not company and len(group) > 1 and not extract_year_text(group[1]):
        company = group[1]
        details = group[2:]

    raw = " | ".join(group)

    if not any([title, company, duration, details]):
        return None

    return {
        "title": title,
        "company": company,
        "duration": duration,
        "details": details[:6],
        "raw": raw,
    }


def extract_experience(text: str) -> list[dict]:
    lines = extract_section_lines(text, "experience")
    entries = [parse_experience_group(group) for group in group_lines(lines)]
    parsed = [entry for entry in entries if entry]

    if parsed:
        return parsed[:10]

    fallback = []
    seen_raw = set()
    all_lines = [line.strip() for line in text.splitlines() if line.strip()]

    for index, line in enumerate(all_lines):
        if extract_year_text(line):
            context = [line]
            if index > 0:
                context.insert(0, all_lines[index - 1])
            if index + 1 < len(all_lines):
                context.append(all_lines[index + 1])
            entry = parse_experience_group(context)
            if entry and entry["raw"] not in seen_raw:
                seen_raw.add(entry["raw"])
                fallback.append(entry)

    return fallback[:10]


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


def normalize_text_value(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def normalize_list_value(value: Any, split_commas: bool = False) -> list[str]:
    items: list[str] = []

    if isinstance(value, list):
        candidates = value
    elif isinstance(value, str):
        if not value.strip():
            return []
        candidates = re.split(r"[,/\n]+", value) if split_commas else value.splitlines()
        if not candidates:
            candidates = [value]
    else:
        return []

    seen: set[str] = set()
    for candidate in candidates:
        text = normalize_text_value(candidate)
        if not text:
            continue
        lowered = text.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        items.append(text)

    return items


def normalize_record_entries(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    if isinstance(value, str) and value.strip():
        return value.splitlines()
    return []


def normalize_llm_payload(payload: dict[str, Any] | None) -> dict[str, Any]:
    normalized = default_llm_payload()
    if not isinstance(payload, dict):
        return normalized

    normalized["name"] = normalize_text_value(payload.get("name"))
    normalized["email"] = normalize_text_value(payload.get("email"))
    normalized["phone"] = normalize_text_value(payload.get("phone"))
    normalized["skills"] = normalize_list_value(payload.get("skills"), split_commas=True)
    normalized["education"] = normalize_record_entries(payload.get("education"))
    normalized["experience"] = normalize_record_entries(payload.get("experience"))
    normalized["summary"] = normalize_text_value(payload.get("summary"))
    return normalized


def merge_string_lists(primary: list[str], secondary: list[str]) -> list[str]:
    merged: list[str] = []
    seen: set[str] = set()

    for source in (primary, secondary):
        for item in source:
            text = normalize_text_value(item)
            if not text:
                continue
            lowered = text.lower()
            if lowered in seen:
                continue
            seen.add(lowered)
            merged.append(text)

    return merged


def parse_education_entry(entry: Any) -> dict:
    if isinstance(entry, dict):
        degree = normalize_text_value(
            entry.get("degree")
            or entry.get("qualification")
            or entry.get("course")
        )
        institution = normalize_text_value(
            entry.get("institution")
            or entry.get("university")
            or entry.get("college")
            or entry.get("school")
        )
        year = normalize_text_value(
            entry.get("year")
            or entry.get("year_range")
            or entry.get("years")
            or entry.get("duration")
        )
        raw = " | ".join(part for part in [degree, institution, year] if part)
        if not raw:
            raw = normalize_text_value(str(entry))
        return {
            "degree": degree or raw,
            "institution": institution,
            "year": year,
            "raw": raw,
        }

    entry_text = normalize_text_value(entry)
    parts = [part.strip() for part in re.split(r"\s+\|\s+", entry_text) if part.strip()]
    parsed = parse_education_group(parts or [entry_text])
    if parsed:
        return parsed
    return {
        "degree": entry_text,
        "institution": "",
        "year": extract_year_text(entry_text),
        "raw": entry_text,
    }


def parse_experience_entry(entry: Any) -> dict:
    if isinstance(entry, dict):
        title = normalize_text_value(
            entry.get("title")
            or entry.get("position")
            or entry.get("role")
        )
        company = normalize_text_value(entry.get("company") or entry.get("organization"))
        duration = normalize_text_value(
            entry.get("duration")
            or entry.get("year_range")
            or entry.get("timeframe")
            or entry.get("years")
            or " - ".join(
                part
                for part in [
                    normalize_text_value(entry.get("start_date")),
                    normalize_text_value(entry.get("end_date")),
                ]
                if part
            )
        )
        description = entry.get("description") or entry.get("details") or entry.get("summary")
        if isinstance(description, list):
            details = [normalize_text_value(item) for item in description if normalize_text_value(item)]
        else:
            detail_text = normalize_text_value(description)
            details = [detail_text] if detail_text else []
        raw = " | ".join(part for part in [title, company, duration, *details] if part)
        if not raw:
            raw = normalize_text_value(str(entry))
        return {
            "title": title or raw,
            "company": company,
            "duration": duration,
            "details": details[:6],
            "raw": raw,
        }

    entry_text = normalize_text_value(entry)
    parts = [part.strip() for part in re.split(r"\s+\|\s+", entry_text) if part.strip()]
    parsed = parse_experience_group(parts or [entry_text])
    if parsed:
        return parsed
    return {
        "title": entry_text,
        "company": "",
        "duration": extract_year_text(entry_text),
        "details": [],
        "raw": entry_text,
    }


def merge_record_lists(primary: list[dict], secondary: list[dict]) -> list[dict]:
    merged: list[dict] = []
    seen: set[str] = set()

    for source in (primary, secondary):
        for item in source:
            raw = normalize_text_value(item.get("raw", ""))
            key = raw.lower() or repr(sorted(item.items()))
            if key in seen:
                continue
            seen.add(key)
            merged.append(item)

    return merged


def education_score(item: dict) -> int:
    return sum(bool(normalize_text_value(item.get(key))) for key in ("degree", "institution", "year"))


def experience_score(item: dict) -> int:
    score = sum(bool(normalize_text_value(item.get(key))) for key in ("title", "company", "duration"))
    if item.get("details"):
        score += 1
    return score


def merge_education_record(primary: dict, fallback: dict) -> dict:
    return {
        "degree": normalize_text_value(primary.get("degree")) or normalize_text_value(fallback.get("degree")),
        "institution": normalize_text_value(primary.get("institution")) or normalize_text_value(fallback.get("institution")),
        "year": normalize_text_value(primary.get("year")) or normalize_text_value(fallback.get("year")),
        "raw": normalize_text_value(primary.get("raw")) or normalize_text_value(fallback.get("raw")),
    }


def merge_experience_record(primary: dict, fallback: dict) -> dict:
    primary_title = normalize_text_value(primary.get("title"))
    primary_duration = normalize_text_value(primary.get("duration"))
    primary_company = normalize_text_value(primary.get("company"))
    use_fallback_title = (
        not primary_title
        or primary_title == primary_duration
        or (primary_company and primary_title == primary_company)
    )

    return {
        "title": normalize_text_value(fallback.get("title")) if use_fallback_title else primary_title,
        "company": primary_company or normalize_text_value(fallback.get("company")),
        "duration": primary_duration or normalize_text_value(fallback.get("duration")),
        "details": primary.get("details") or fallback.get("details") or [],
        "raw": normalize_text_value(primary.get("raw")) or normalize_text_value(fallback.get("raw")),
    }


def select_education_records(primary: list[dict], fallback: list[dict]) -> list[dict]:
    if not primary:
        return fallback
    if not fallback:
        return primary
    if len(primary) == len(fallback):
        return [merge_education_record(item, fallback[index]) for index, item in enumerate(primary)]
    return primary if max(education_score(item) for item in primary) >= 2 else fallback


def select_experience_records(primary: list[dict], fallback: list[dict]) -> list[dict]:
    if not primary:
        return fallback
    if not fallback:
        return primary
    if len(primary) == len(fallback):
        return [merge_experience_record(item, fallback[index]) for index, item in enumerate(primary)]
    return primary if max(experience_score(item) for item in primary) >= 4 else fallback


def build_json(
    text: str,
    llm_payload: dict[str, Any] | None = None,
    name_candidates: list[str] | None = None,
) -> dict:
    """Build the final parsed resume JSON using rule-based extraction only.

    The llm_payload parameter is kept for backward compatibility but is
    no longer used.  All extraction is done via fast regex + spaCy rules.
    """
    name, _ = extract_name(text, header_candidates=name_candidates)
    email = extract_email(text)
    phone = extract_phone(text)
    skills = extract_skills(text)
    education = extract_education(text)
    experience = extract_experience(text)
    summary = extract_summary(text)
    projects = extract_projects(text)
    certifications = extract_certifications(text)

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": skills,
        "education": education,
        "experience": experience,
        "summary": summary,
        "projects": projects,
        "certifications": certifications,
    }
