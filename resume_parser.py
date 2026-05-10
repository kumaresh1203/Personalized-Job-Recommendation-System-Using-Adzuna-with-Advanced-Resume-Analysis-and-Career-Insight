import pdfplumber
import docx
import re
import os
from datetime import datetime

from skills_loader import ALL_SKILLS, SOFT_SKILLS

TECHNICAL_SKILLS = ALL_SKILLS - SOFT_SKILLS

STRICT_SKILLS = {"go", "r programming", "c", "sql", "vue", "css", "ios", "aws", "gcp", "git", "nlp", "r", "ai"}

def extract_text_from_pdf(file_path):
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"PDF extraction error: {e}")
    return text

def extract_text_from_docx(file_path):
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"DOCX extraction error: {e}")
    return text

def extract_text(file_path):
    if file_path.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.lower().endswith(".docx"):
        return extract_text_from_docx(file_path)
    raise ValueError("Unsupported file format")

_SKILLS_SECTION_HEADERS = re.compile(
    r'^\s*(technical\s+skills?|skills?|languages?\s+known|languages?\s+&\s+tools?'
    r'|tools?\s+&\s+technologies?|technologies?|core\s+competenc|key\s+skills?'
    r'|programming\s+languages?|frameworks?|tech\s+stack|expertise|proficienc)',
    re.IGNORECASE
)

_NON_SKILLS_SECTION_HEADERS = re.compile(
    r'^\s*(education|experience|work|employment|internship|projects?|certifi'
    r'|courses?|training|achievements?|awards?|publications?|interests?'
    r'|summary|objective|about|hobbies|references?|activities)',
    re.IGNORECASE
)

def _extract_skills_sections(text):
    lines = text.splitlines()
    inside = False
    collected = []

    for line in lines:
        stripped = line.strip()
        # Entering a skills section
        if _SKILLS_SECTION_HEADERS.match(stripped) and len(stripped) < 70:
            inside = True
            continue
        # Leaving a skills section when another section starts
        if inside and _NON_SKILLS_SECTION_HEADERS.match(stripped) and len(stripped) < 70:
            inside = False
        if inside:
            collected.append(line)

    return "\n".join(collected)


def extract_skills(text):
    skills_text = _extract_skills_sections(text)
    if not skills_text.strip():
        skills_text = text

    cleaned_skills_section = re.sub(r'\S+@\S+|\+?\d[\d\s\-()]{8,}|http[s]?://\S+', ' ', skills_text.lower())
    cleaned_full_text = re.sub(r'\S+@\S+|\+?\d[\d\s\-()]{8,}|http[s]?://\S+', ' ', text.lower())
    extracted = set()

    # Technical skills — from skills section only
    for skill in TECHNICAL_SKILLS:
        if skill in STRICT_SKILLS:
            pattern = r'(?<![a-z0-9])' + re.escape(skill) + r'(?![a-z0-9])'
        else:
            pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, cleaned_skills_section):
            extracted.add(skill.title())

    # Common abbreviation aliases — also from skills section
    for abbr, full in {'js': 'JavaScript', 'ts': 'TypeScript', 'ml': 'Machine Learning',
                       'tf': 'TensorFlow', 'k8s': 'Kubernetes'}.items():
        if re.search(r'(?<![a-z])' + abbr + r'(?![a-z])', cleaned_skills_section):
            extracted.add(full)

    # Soft skills — scan the FULL resume text so mentions in summary/experience are caught
    for skill in SOFT_SKILLS:
        if re.search(r'\b' + re.escape(skill) + r'\b', cleaned_full_text):
            extracted.add(skill.title())

    normalized = {}
    for s in extracted:
        key = s.lower()
        if key not in normalized or len(s) > len(normalized[key]):
            normalized[key] = s
    return sorted(normalized.values())

def extract_email(text):
    match = re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text)
    return match[0] if match else "Not found"

def extract_phone(text):
    for pattern in [r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', r'\+?\d{10,15}']:
        match = re.findall(pattern, text)
        if match:
            return match[0]
    return "Not found"

def extract_experience_years(text):
    text_lower = text.lower()

    if any(x in text_lower for x in ['final-year', 'final year', 'currently pursuing', 'student']):
        return 0
    has_internship = 'internship' in text_lower or 'intern' in text_lower
    has_certificate = 'certificate' in text_lower or 'certification' in text_lower
    has_work_exp = any(x in text_lower for x in ['work experience', 'employment', 'employed',
                                                   'software engineer', 'developer at'])
    if (has_internship or has_certificate) and not has_work_exp:
        return 0

    max_years = 0
    for pattern in [r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience',
                    r'experience[:\s]+(\d+)\+?\s*(?:years?|yrs?)']:
        matches = re.findall(pattern, text_lower)
        if matches:
            max_years = max(max_years, max(int(m) for m in matches))

    if has_work_exp:
        year_ranges = re.findall(r'(20\d{2})\s*[-–—]\s*(20\d{2}|present|current)', text_lower)
        total_years = sum(
            (datetime.now().year if 'present' in end or 'current' in end else int(end)) - int(start)
            for start, end in year_ranges
        )
        max_years = max(max_years, total_years)

    return max_years


def extract_education(text):
    text_lower = text.lower()
    lines = text.splitlines()
    education_context = []
    in_education = False

    for line in lines:
        line_lower = line.lower().strip()
        if re.search(r'\b(?:education|academic|qualification)\b', line_lower) and len(line) < 50:
            in_education = True
            continue
        if in_education and any(kw in line_lower for kw in ['experience', 'skills', 'projects']):
            break
        if in_education and len(line.strip()) > 5:
            education_context.append(line_lower)

    search_text = " ".join(education_context) if education_context else text_lower

    if re.search(r'\bph\.?\s*d\.?\b|\bdoctorate\b', search_text):
        return {"degrees": ["Ph.D."], "highest": "Ph.D.", "level": "Doctoral"}

    for pattern in [r'\bm\.?\s*tech\b', r'\bm\.?\s*sc\b', r'\bm\.?\s*b\.?\s*a\.?\b',
                    r'\bmaster\s+of\s+\w+', r"\bmaster'?s\s+degree\b", r'\bpost\s*graduate\b']:
        if re.search(pattern, search_text):
            return {"degrees": ["Master's"], "highest": "Master's", "level": "Postgraduate"}

    for pattern in [r'\bb\.?\s*tech\b', r'\bb\.?\s*e\.?\b', r'\bb\.?\s*sc\b',
                    r'\bbachelor\s+of\s+\w+', r"\bbachelor'?s\s+degree\b", r'\bunder\s*graduate\b']:
        if re.search(pattern, search_text):
            return {"degrees": ["Bachelor's"], "highest": "Bachelor's", "level": "Undergraduate"}

    return {"degrees": [], "highest": "Not Specified", "level": "Unknown"}


def extract_summary(text):
    lines = text.splitlines()
    keywords = ["professional summary", "summary", "profile", "objective", "about"]
    stop_keywords = ["education", "skills", "experience", "projects"]
    capture = False
    collected = []

    for line in lines:
        clean = line.strip()
        lower = clean.lower()
        if any(lower.startswith(kw) or lower == kw for kw in keywords) and len(clean) < 50:
            capture = True
            continue
        if capture and any(lower.startswith(kw) for kw in stop_keywords):
            break
        if capture and len(clean) > 20:
            if '@' not in clean and 'http' not in lower and not re.search(r'\+?\d{10,}', clean):
                collected.append(clean)
        if len(' '.join(collected)) > 500:
            break

    if collected:
        return " ".join(collected)[:600].strip()

    if 'final-year' in text.lower() or 'final year' in text.lower():
        return "Final-year student seeking entry-level opportunities to apply technical skills in real-world applications."
    return "Motivated professional seeking opportunities to apply skills and contribute to innovative solutions."

def analyze_resume(file_path):
    try:
        text = extract_text(file_path)
        if not text.strip():
            return {"success": False, "error": "Empty resume"}

        skills = extract_skills(text)
        experience_years = extract_experience_years(text)
        education = extract_education(text)
        technical_skills = [s for s in skills if s.lower() in TECHNICAL_SKILLS]
        soft_skills = [s for s in skills if s.lower() in SOFT_SKILLS]

        return {
            "success": True,
            "filename": os.path.basename(file_path),
            "contact": {
                "email": extract_email(text),
                "phone": extract_phone(text)
            },
            "skills": skills,
            "technical_skills": technical_skills,
            "soft_skills": soft_skills,
            "skills_count": len(skills),
            "experience_years": experience_years,
            "experience_level": (
                "Fresher" if experience_years < 1 else
                "Junior" if experience_years < 3 else
                "Mid-Level" if experience_years < 5 else "Senior"
            ),
            "education": education,
            "education_level": education.get("level", "Unknown"),
            "summary": extract_summary(text),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}