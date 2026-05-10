import pandas as pd
import os

_CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roles_and_skills.csv")

# Exported so resume_parser.py and any other module can import this directly
SOFT_SKILLS = {
    "communication", "teamwork", "problem solving", "leadership",
    "time management", "analytical thinking", "critical thinking",
    "collaboration", "adaptability", "creativity"
}


def load_all_skills():
    df = pd.read_csv(_CSV_PATH)
    df.columns = [c.strip().lower() for c in df.columns]

    skills = set()
    for skills_str in df["skills"]:
        for skill in str(skills_str).split(","):
            skills.add(skill.strip().lower())

    skills.discard("")
    skills.update(SOFT_SKILLS)
    return skills


# Called once at import time
ALL_SKILLS = load_all_skills()