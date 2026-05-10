import pandas as pd
import json

CSV_PATH = "roles_and_skills.csv"
OUTPUT_PATH = "career_dataset.json"

def build_dataset():
    df = pd.read_csv(CSV_PATH)
    df.columns = [c.strip().lower() for c in df.columns]

    if "role" not in df.columns or "skills" not in df.columns:
        raise ValueError(f"CSV must have 'role' and 'skills' columns. Found: {list(df.columns)}")

    final_data = {}
    for _, row in df.iterrows():
        role = str(row["role"]).strip()
        skills = [s.strip().lower() for s in str(row["skills"]).split(",") if s.strip()]
        if role and skills:
            final_data[role] = {"skills": skills}

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=4)

if __name__ == "__main__":
    build_dataset()