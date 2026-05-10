import os
import logging
import traceback
import threading
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

logging.disable(logging.WARNING)

from dotenv import load_dotenv
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

from resume_parser import analyze_resume
from recommender import recommend_jobs
from career_insights import generate_career_insights
from job_database_enhanced import get_all_jobs

#App Config 
app = Flask(__name__)

UPLOAD_FOLDER      = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "docx"}

app.config["UPLOAD_FOLDER"]      = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

#  Background job cache
_job_cache      = []
_job_cache_lock = threading.Lock()
_jobs_ready     = threading.Event()

def _warm_job_cache():
    global _job_cache
    try:
        jobs = get_all_jobs(force_refresh=False)
        with _job_cache_lock:
            _job_cache = jobs
    except Exception:
        pass
    finally:
        _jobs_ready.set()

if os.environ.get("WERKZEUG_RUN_MAIN") == "true" or not app.debug:
    threading.Thread(target=_warm_job_cache, daemon=True).start()

def _get_cached_jobs(force_refresh=False):
    if force_refresh:
        return get_all_jobs(force_refresh=True)
    _jobs_ready.wait(timeout=90)
    with _job_cache_lock:
        return list(_job_cache)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

#Routes 
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        if "resume" not in request.files:
            return jsonify({"error": "No file uploaded"}), 400
        file = request.files["resume"]
        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400
        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file. Use PDF or DOCX"}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        resume_data = analyze_resume(filepath)
        if not resume_data.get("success"):
            return jsonify({"error": resume_data.get("error", "Failed to analyze resume")}), 500

        force_refresh = request.form.get("force_refresh", "false").lower() == "true"
        all_jobs = _get_cached_jobs(force_refresh=force_refresh)
        if not all_jobs:
            all_jobs = get_all_jobs(force_refresh=True)
            with _job_cache_lock:
                _job_cache[:] = all_jobs

        recommended_jobs = recommend_jobs(resume_data, all_jobs, top_n=20)
        career_result   = generate_career_insights(resume_data)
        career_analysis = career_result.get("all_career_scores", {})
        response = {
            "success": True,
            "education_level":  resume_data.get("education_level", "Unknown"),
            "experience_years": resume_data.get("experience_years", 0),
            "experience_level": resume_data.get("experience_level", "Not Specified"),
            "summary":          resume_data.get("summary", ""),
            "contact":          resume_data.get("contact", {}),
            "skills":           resume_data.get("skills", []),
            "technical_skills": resume_data.get("technical_skills", []),
            "soft_skills":      resume_data.get("soft_skills", []),
            "skills_count":     resume_data.get("skills_count", 0),
            "recommended_jobs": [
                {
                    "title":           job.get("title"),
                    "company":         job.get("company"),
                    "location":        job.get("location"),
                    "match_score":     job.get("match_score"),
                    "matching_skills": job.get("matching_skills", []),
                    "is_remote":       job.get("is_remote", False),
                    "apply_link":      job.get("apply_link", "")
                }
                for job in recommended_jobs
            ],
            "career_insights": {
                career: {
                    "match_percent":  data["match_percentage"],
                    "matched_skills": data.get("matched_skills", []),
                    "missing_core":   data.get("missing_core", []),
                }
                for career, data in career_analysis.items()
            } if career_analysis else {},
        }
        return jsonify(response)

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Error: {str(e)}"}), 500

@app.route("/refresh-jobs", methods=["POST"])
def refresh_jobs():
    global _job_cache
    try:
        jobs = get_all_jobs(force_refresh=True)
        with _job_cache_lock:
            _job_cache = jobs
        _jobs_ready.set()
        return jsonify({"success": True, "jobs_loaded": len(jobs)})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500

# Error Handlers 
@app.errorhandler(413)
def file_too_large(e):
    return jsonify({"error": "File too large (max 16MB)"}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "Internal server error"}), 500

#Run Server 
if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("SKILL-BASED JOB & CAREER GUIDE")
    print("=" * 50)
    print("Server:      http://127.0.0.1:5000")
    print("=" * 50 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)