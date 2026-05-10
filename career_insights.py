import json
import os
import math
from skill_resources import get_resources

DATASET_PATH       = os.path.join(os.path.dirname(os.path.abspath(__file__)), "career_dataset.json")
MIN_MATCH_THRESHOLD = 10
TOP_ROLES_LIMIT     = 20

# Skill dependency map — skill: [prerequisites]
_SKILL_DEPENDENCIES = {
    "pandas":          ["python"],
    "numpy":           ["python"],
    "matplotlib":      ["python", "numpy"],
    "scikit-learn":    ["python", "numpy", "pandas"],
    "tensorflow":      ["python", "numpy", "machine learning"],
    "pytorch":         ["python", "numpy", "deep learning"],
    "keras":           ["python", "tensorflow"],
    "transformers":    ["python", "deep learning", "nlp"],
    "opencv":          ["python", "numpy"],
    "django":          ["python", "sql"],
    "flask":           ["python"],
    "fastapi":         ["python", "rest api"],
    "node.js":         ["javascript"],
    "express":         ["javascript", "node.js"],
    "react":           ["javascript", "html", "css"],
    "redux":           ["javascript", "react"],
    "vue":             ["javascript", "html", "css"],
    "angular":         ["javascript", "html", "css", "typescript"],
    "typescript":      ["javascript"],
    "machine learning":["python", "statistics", "numpy"],
    "deep learning":   ["machine learning", "numpy"],
    "nlp":             ["python", "machine learning"],
    "computer vision": ["python", "deep learning", "opencv"],
    "docker":          ["linux"],
    "kubernetes":      ["docker", "linux"],
    "terraform":       ["aws"],
    "jenkins":         ["linux", "ci/cd"],
    "ci/cd":           ["linux"],
    "cloud architecture": ["aws"],
    "spark":           ["python", "sql"],
    "hadoop":          ["linux", "sql"],
    "airflow":         ["python", "sql"],
    "kotlin":          ["java"],
    "swiftui":         ["swift"],
    "react native":    ["react", "javascript"],
    "ethical hacking": ["network security", "linux"],
    "postgresql":      ["sql"],
    "redis":           ["sql"],
    "rest api":        [],
    "graphql":         ["rest api", "javascript"],
    "algorithms":      ["data structures"],
    "selenium":        ["python"],
    "css":             ["html"],
    "prototyping":     ["figma"],
    "wireframing":     ["figma"],
    "product strategy":["market research"],
    "stakeholder management": ["communication"],
    "solidity":        ["ethereum", "javascript"],
    "smart contracts": ["solidity", "ethereum"],
    "llm":             ["python", "machine learning"],
    "langchain":       ["python", "llm"],
    "prompt engineering": ["llm"],
    "mlops":           ["python", "machine learning", "docker", "ci/cd"],
    "spring":          ["java"],
    "postman":         [],
    # Leaf nodes (no prerequisites)
    "python": [], "java": [], "javascript": [], "html": [], "sql": [], "linux": [],
    "git": [], "aws": [], "azure": [], "gcp": [], "swift": [], "figma": [],
    "statistics": [], "data structures": [], "network security": [], "cryptography": [],
    "ethereum": [], "mongodb": [], "agile": [], "communication": [], "market research": [],
    "user research": [], "manual testing": [], "test cases": [], "automation testing": [],
    "xml": [], "xcode": [], "objective-c": [], "power bi": [], "excel": [],
    "tableau": [], "data visualization": [],
}


def _order_missing_skills(missing_skills, known_skills):
    """Topological sort of missing skills so prerequisites come first."""
    skill_set = set(s.lower() for s in missing_skills)
    in_degree = {s: 0 for s in skill_set}
    graph     = {s: [] for s in skill_set}

    for skill in skill_set:
        for dep in _SKILL_DEPENDENCIES.get(skill, []):
            if dep in skill_set:
                graph[dep].append(skill)
                in_degree[skill] += 1

    queue   = sorted(s for s in skill_set if in_degree[s] == 0)
    ordered = []
    while queue:
        current = queue.pop(0)
        ordered.append(current)
        for neighbor in sorted(graph[current]):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    remaining = [s for s in skill_set if s not in ordered]
    return ordered + sorted(remaining)


def load_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_career_insights(resume_data):
    dataset       = load_dataset()
    resume_skills = set(s.lower().strip() for s in resume_data.get("skills", []))
    results       = {}

    for role, data in dataset.items():
        role_skills = data.get("skills", [])
        if not role_skills:
            continue

        role_skills_set = set(role_skills)
        matched_skills  = sorted(resume_skills & role_skills_set)
        missing_skills  = sorted(s for s in role_skills if s not in resume_skills)

        raw           = len(matched_skills) / len(role_skills_set)
        match_percent = round(min(math.sqrt(raw) * 100, 100), 1)

        if match_percent < MIN_MATCH_THRESHOLD:
            continue

        ordered_missing = _order_missing_skills(missing_skills, list(resume_skills))

        missing_with_resources = [
            {"skill": s, "resources": get_resources(s)}
            for s in ordered_missing
        ]

        results[role] = {
            "match_percentage": match_percent,
            "matched_skills":   matched_skills,
            "missing_core":     missing_with_resources,
        }

    sorted_results = dict(
        sorted(results.items(),
               key=lambda x: x[1]["match_percentage"],
               reverse=True)[:TOP_ROLES_LIMIT]
    )
    return {"all_career_scores": sorted_results}