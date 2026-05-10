import re

BLOCKED_TITLES = ["writer", "copywriter", "recruiter", "contractor"]

MIN_JOBS = 8
MAX_JOBS = 20


def score_jobs(resume_skills, jobs, min_score, min_matches):
    resume_set = set(s.lower() for s in resume_skills)
    results = []
    for job in jobs:
        if any(t in job.get("title", "").lower() for t in BLOCKED_TITLES):
            continue

        job_skills = job.get("required_skills", [])
        if len(job_skills) < 3:
            continue

        job_set       = set(s.lower() for s in job_skills)
        matched       = resume_set & job_set
        matched_count = len(matched)
        score         = round((matched_count / len(job_set)) * 100, 2) if job_set else 0.0

        if score < min_score or matched_count < min_matches:
            continue

        job_map  = {s.lower(): s for s in job_skills}
        job_copy = job.copy()
        job_copy["match_score"]     = score
        job_copy["matching_skills"] = [job_map[s] for s in resume_set if s in job_map]
        results.append(job_copy)

    return sorted(results, key=lambda x: x["match_score"], reverse=True)


def recommend_jobs(resume_data, jobs, top_n=MAX_JOBS):
    if not jobs:
        return []
    resume_skills = [s for s in (resume_data.get("skills") or []) if s and str(s).strip()]
    if not resume_skills:
        return []
    top_n = min(top_n, MAX_JOBS)

    results = score_jobs(resume_skills, jobs, min_score=15, min_matches=2)

    if len(results) < MIN_JOBS:
        results = score_jobs(resume_skills, jobs, min_score=5, min_matches=1)

    # Long resumes: one overlapping skill can be <5% of listed skills — still show something
    if len(results) < MIN_JOBS:
        results = score_jobs(resume_skills, jobs, min_score=0, min_matches=1)

    return results[:top_n]