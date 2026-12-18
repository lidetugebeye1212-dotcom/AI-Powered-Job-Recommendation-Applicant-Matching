# AI-Powered Job Recommendation & Applicant Matching System

A full-stack **Django REST Framework + React (Tailwind CSS)** platform connecting job applicants and employers with resume parsing, hybrid AI matching, personalized job recommendations, application tracking, notifications, and role-based analytics.

## Architecture Overview

- **Backend (`backend/`)**: Modular Django REST API (`accounts`, `applicants`, `employers`, `jobs`, `resumes`, `ai_engine`, `matching`, `recommendations`, `applications`, `notifications`, `analytics`) with JWT authentication (`SimpleJWT`) and PostgreSQL.
- **AI Engine (`backend/ai_engine/`)**:
  - `resume_parser.py` & `skill_extractor.py`: Extracts text from `.docx` and `.pdf` resumes and identifies normalized skills and sections without mutating the original file.
  - `embeddings.py`, `similarity.py`, `matching_model.py`: Reproducible hybrid scoring (`hybrid-tfidf-v1`) combining skill overlap (50%), experience alignment (20%), education (10%), and TF-IDF cosine similarity (20%).
  - `recommendation_model.py`: Adds work-type and job-title preference alignment and generates human-readable match reasons.
- **Frontend (`frontend/`)**: Vite + React + Tailwind CSS single-page app with role-specific dashboards for Applicants, Employers, and Administrators.

## Local Development Setup

### 1. Backend
```powershell
cd AI_JOB_RECOMMENDATION_SYSTEM\backend
copy .env.example .env
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver
```

### 2. Frontend
```powershell
cd AI_JOB_RECOMMENDATION_SYSTEM\frontend
copy .env.example .env
npm install
npm run dev
```

### 3. Docker Compose (Production-style)
```powershell
cd AI_JOB_RECOMMENDATION_SYSTEM
docker compose up --build
```

## API Endpoints Summary

- `GET /api/v1/health/` — Health check
- `POST /api/v1/auth/register/`, `/login/`, `/token/refresh/`, `GET|PATCH /me/`, `POST /change-password/`
- `GET|PATCH /api/v1/applicants/me/`, CRUD on `/skills/`, `/educations/`, `/experiences/`, `/certifications/`
- `GET|PATCH /api/v1/employers/me/`, CRUD on `/api/v1/employers/companies/`
- `GET|POST /api/v1/jobs/`, `POST /api/v1/jobs/<id>/close/`
- `POST /api/v1/resumes/`, `GET|PATCH /api/v1/resumes/<id>/parsed-data/`, `POST /apply-skills/`, `POST /set-primary/`
- `GET /api/v1/matching/my-jobs/`, `/jobs/<id>/score/`, `/jobs/<id>/candidates/`
- `GET /api/v1/recommendations/my-jobs/`, `/history/`, `POST /<id>/feedback/`, `GET /jobs/<id>/candidates/`
- `GET|POST /api/v1/applications/`, `POST /<id>/withdraw/`, `/<id>/status/`, `/<id>/interviews/`
- `GET /api/v1/notifications/`, `POST /mark-read/`, `/mark-all-read/`
- `GET /api/v1/analytics/platform/`, `/employer/`, `/applicant/`

## AI Model Notes & Limitations

- The current scoring model (`hybrid-tfidf-v1`) uses deterministic TF-IDF lexical similarity and exact normalized skill matching; synonyms (e.g., `JS` vs `JavaScript`) are not automatically aliased unless added to `KNOWN_SKILLS`.
- Match scores are decision-support aids and should not be used as the sole automated hiring filter.
