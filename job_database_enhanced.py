from job_scraper import FreeJobScraper
import logging
import json
import os

logger = logging.getLogger(__name__)

def _load_queries():
    dataset_path = os.path.join(os.path.dirname(__file__), "career_dataset.json")
    try:
        with open(dataset_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [f"{role.lower().replace('/', ' ')} India" for role in data.keys()]
    except Exception as e:
        logger.warning(f"Could not load career_dataset.json: {e}. Using fallback.")
        return ["software developer India", "data scientist India", "backend developer India"]

def get_all_jobs(force_refresh=False):
    scraper  = FreeJobScraper()
    all_jobs = []
    for query in _load_queries():
        try:
            jobs = scraper.fetch_all_jobs(query, "India", use_cache=not force_refresh, pages=3)
            all_jobs.extend(jobs)
        except Exception as e:
            logger.error(f"Error fetching {query}: {e}")

    seen = set()
    unique_jobs = []
    for job in all_jobs:
        key = f"{job['title']}_{job['company']}".lower()
        if key not in seen:
            seen.add(key)
            unique_jobs.append(job)

    return unique_jobs