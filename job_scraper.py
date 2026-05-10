import requests
import os
import re
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
import logging
from skills_loader import ALL_SKILLS

logger = logging.getLogger(__name__)

CACHE_DIR = Path("cache")
CACHE_DURATION_HOURS = 6
CACHE_DIR.mkdir(exist_ok=True)

SKILLS_LIST = list(ALL_SKILLS)

STRICT_SKILLS = {'go', 'sql', 'vue', 'css', 'ios', 'aws', 'gcp', 'git', 'nlp', 'ai', 'r', 'r programming', 'c'}

APPLY_LINK_PATTERNS = [
    (r'(https?://(?:www\.)?(?:in\.)?linkedin\.com/jobs/view/[^\s<>"\']+)', 100),
    (r'(https?://(?:www\.)?linkedin\.com/[^\s<>"\']*job[^\s<>"\']*)', 90),
    (r'(https?://(?:www\.)?indeed\.(?:com|co\.in)/(?:viewjob|rc/clk)[^\s<>"\']+)', 95),
    (r'(https?://(?:www\.)?indeed\.(?:com|co\.in)/[^\s<>"\']*job[^\s<>"\']*)', 85),
    (r'(https?://(?:www\.)?naukri\.com/job-listings[^\s<>"\']+)', 95),
    (r'(https?://(?:www\.)?naukri\.com/[^\s<>"\']*job[^\s<>"\']*)', 85),
    (r'(https?://[^\s<>"\']+/careers?/[^\s<>"\']+)', 80),
    (r'(https?://[^\s<>"\']+/jobs?/[^\s<>"\']+)', 80),
    (r'(https?://careers?\.[^\s<>"\']+)', 75),
    (r'(https?://[^\s<>"\']+/apply[^\s<>"\']*)', 60),
]


class FreeJobScraper:

    def __init__(self):
        self.adzuna_app_id  = os.getenv('ADZUNA_APP_ID', '')
        self.adzuna_app_key = os.getenv('ADZUNA_APP_KEY', '')
        self.credentials_ok = bool(self.adzuna_app_id and self.adzuna_app_key)

    def _get_cache_file(self, query, location):
        cache_key = f"{query}_{location}".replace(" ", "_").replace("/", "_").replace("\\", "_").lower()
        return CACHE_DIR / f"{cache_key}.json"

    def _is_cache_valid(self, cache_file):
        if not cache_file.exists():
            return False
        age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
        return age < timedelta(hours=CACHE_DURATION_HOURS)

    def _load_cache(self, query, location):
        cache_file = self._get_cache_file(query, location)
        if self._is_cache_valid(cache_file):
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Cache read error: {e}")
        return []

    def _save_cache(self, query, location, jobs):
        cache_file = self._get_cache_file(query, location)
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(jobs, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Cache write error: {e}")

    def _extract_skills(self, text):
        text_lower = text.lower()
        found = []
        for skill in SKILLS_LIST:
            if skill in STRICT_SKILLS:
                pattern = r'(?<![a-z0-9])' + re.escape(skill) + r'(?![a-z0-9])'
            else:
                pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found.append(skill.title())
        return list(set(found))

    def _extract_experience(self, text):
        text_lower = text.lower()
        if 'fresher' in text_lower or 'entry level' in text_lower:
            return '0-1 years'
        elif '0-2' in text_lower or '0-3' in text_lower:
            return '0-2 years'
        elif '2-4' in text_lower or '2-5' in text_lower:
            return '2-4 years'
        elif '5+' in text_lower or 'senior' in text_lower:
            return '5+ years'
        return 'Not specified'

    def _clean_description(self, description):
        clean = re.sub(r'<[^>]+>', ' ', description)
        return re.sub(r'\s+', ' ', clean).strip()

    def _format_salary(self, min_sal, max_sal):
        if min_sal and max_sal:
            return f"₹{min_sal:,.0f} - ₹{max_sal:,.0f}"
        elif min_sal:
            return f"₹{min_sal:,.0f}+"
        return 'Not specified'

    def _extract_best_apply_link(self, description, job_data):
        if not description:
            return job_data.get('redirect_url', '')
        best_link, best_score = None, 0
        for pattern, score in APPLY_LINK_PATTERNS:
            matches = re.findall(pattern, description, re.IGNORECASE)
            if matches:
                link = matches[0]
                if score > best_score and len(link) >= 15 and link.lower().startswith('http') \
                        and not any(b in link.lower() for b in ['adzuna', 'facebook.com', 'twitter.com']):
                    best_link, best_score = link, score
        return best_link or job_data.get('redirect_url', '')

    def fetch_jobs_adzuna(self, query, location, max_results=50, page=1):
        if not self.credentials_ok:
            return []
        url = f"https://api.adzuna.com/v1/api/jobs/in/search/{page}"
        params = {
            'app_id': self.adzuna_app_id,
            'app_key': self.adzuna_app_key,
            'results_per_page': max_results,
            'what': query,
            'where': location,
            'sort_by': 'date'
        }
        for attempt in range(3):
            try:
                response = requests.get(url, params=params, timeout=15)
            except Exception as e:
                logger.error(f"Adzuna fetch error: {e}")
                return []

            if response.status_code == 401:
                logger.error("Adzuna authentication failed — check API credentials")
                return []
            if response.status_code in (429, 500, 503):
                wait = 2 ** attempt
                time.sleep(wait)
                continue
            if response.status_code != 200:
                logger.error(f"Adzuna API error: HTTP {response.status_code}")
                return []

            formatted = []
            for job in response.json().get('results', []):
                description = job.get('description', '')
                formatted.append({
                    'id':                  f"adzuna_{job.get('id', len(formatted))}",
                    'title':               job.get('title', 'Not specified'),
                    'company':             job.get('company', {}).get('display_name', 'Not specified'),
                    'location':            job.get('location', {}).get('display_name', location),
                    'description':         self._clean_description(description)[:500],
                    'required_skills':     self._extract_skills(description + ' ' + job.get('title', '')),
                    'salary':              self._format_salary(job.get('salary_min'), job.get('salary_max')),
                    'experience_required': self._extract_experience(description),
                    'apply_link':          self._extract_best_apply_link(description, job),
                    'source':              'Adzuna',
                    'is_remote':           'remote' in job.get('title', '').lower(),
                    'posted_date':         job.get('created', datetime.now().isoformat())
                })
            return formatted
        return []

    def fetch_all_jobs(self, query, location, use_cache=True, pages=3):
        if use_cache:
            cached = self._load_cache(query, location)
            if cached:
                return cached

        all_jobs = []
        for page in range(1, pages + 1):
            jobs = self.fetch_jobs_adzuna(query, location, page=page)
            if jobs:
                all_jobs.extend(jobs)

        seen   = set()
        unique = []
        for job in all_jobs:
            if job['id'] not in seen:
                seen.add(job['id'])
                unique.append(job)

        if unique:
            self._save_cache(query, location, unique)

        return unique


def get_free_jobs(query="python developer", location="India", use_cache=True, pages=3):
    return FreeJobScraper().fetch_all_jobs(query, location, use_cache, pages=pages)