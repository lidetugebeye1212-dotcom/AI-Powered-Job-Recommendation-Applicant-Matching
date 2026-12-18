# AI-Powered Job Recommendation & Applicant Matching

<div align="center">

**Better matches for job seekers. A clearer shortlist for employers.**

A full-stack recruitment platform that turns applicant profiles, resumes, and job requirements into explainable job recommendations and candidate matches.

[Explore the project](https://github.com/lidetugebeye1212-dotcom/AI-Powered-Job-Recommendation-Applicant-Matching) · [Report a bug](https://github.com/lidetugebeye1212-dotcom/AI-Powered-Job-Recommendation-Applicant-Matching/issues)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Django REST Framework](https://img.shields.io/badge/API-Django%20REST-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/Frontend-React-20232A?logo=react&logoColor=61DAFB)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Deploy-Docker-2496ED?logo=docker&logoColor=white)

</div>

---

## The idea

Finding the right role—or the right person for it—should take more than keyword searches. This project brings applicants and employers together in one platform, using resume parsing and a transparent matching score to make relevant opportunities easier to discover.

Applicants can build a professional profile, upload a resume, explore recommendations, and follow their applications. Employers can publish jobs, review ranked candidates, and manage the application process. Administrators have access to platform analytics.

## What you can do

| For applicants | For employers |
| --- | --- |
| Build a profile with skills, experience, and education | Create company profiles and job listings |
| Upload PDF or DOCX resumes for text and skill extraction | Review candidates ranked against a job |
| Get job recommendations with match explanations | See match scores and matched or missing skills |
| Apply for jobs and track application updates | Manage applications and interview details |

**Across the platform:** JWT authentication, role-aware APIs, in-app notifications, and applicant, employer, and platform analytics.

## How matching works

The current `hybrid-tfidf-v1` scorer combines four signals into an explainable match score:

| Signal | Weight |
| --- | ---: |
| Required and optional skill overlap | 50% |
| Experience alignment | 20% |
| Education profile | 10% |
| TF-IDF text similarity | 20% |

Job recommendations can also receive preference bonuses for a matching work type and desired job title. The API returns score details, matched and missing skills, and a model version so results can be interpreted.

> **Fair hiring note:** Scores are decision-support signals, not a substitute for human review or a standalone hiring decision. Skill matching currently relies on normalized skill names; equivalent terms are not automatically recognized unless they are represented in the skill vocabulary.

## Architecture

```mermaid
flowchart LR
    Applicant[Applicant] --> UI[React + Vite]
    Employer[Employer] --> UI
    Admin[Administrator] --> UI
    UI -->|REST API / JWT| API[Django REST Framework]
    API --> Profiles[Profiles, jobs & applications]
    API --> AI[Resume parsing & matching]
    API --> PostgreSQL[(PostgreSQL)]
    AI --> PostgreSQL
```

### Technology

- **Frontend:** React, Vite, Tailwind CSS, React Router, Axios
- **Backend:** Python, Django, Django REST Framework, Simple JWT
- **Data:** PostgreSQL
- **Delivery:** Docker Compose, Nginx, Gunicorn

## Get started

### Run the complete stack with Docker

Prerequisites: [Docker Desktop](https://www.docker.com/products/docker-desktop/) with Docker Compose.

From the repository root:

```powershell
cd AI_JOB_RECOMMENDATION_SYSTEM
Copy-Item backend\.env.example backend\.env
docker compose up --build
```

Once the containers are ready:

- **Web app:** [http://localhost](http://localhost)
- **API health check:** [http://localhost:8000/api/v1/health/](http://localhost:8000/api/v1/health/)

Stop the stack with `Ctrl+C`, or run `docker compose down` from `AI_JOB_RECOMMENDATION_SYSTEM`. PostgreSQL data and uploaded media are stored in Docker volumes.

### Run frontend and backend separately

For local development, start a PostgreSQL instance and configure the database values in `AI_JOB_RECOMMENDATION_SYSTEM\backend\.env`.

**Backend** (PowerShell, from the repository root):

```powershell
cd AI_JOB_RECOMMENDATION_SYSTEM\backend
Copy-Item .env.example .env
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

**Frontend**, in a second terminal from the repository root:

```powershell
cd AI_JOB_RECOMMENDATION_SYSTEM\frontend
Copy-Item .env.example .env
npm install
npm run dev
```

The frontend development server prints its local URL when it starts. Its API base URL is configured with `VITE_API_BASE_URL` in `frontend\.env`.

## API at a glance

All application endpoints are versioned under `/api/v1/`.

| Area | Base path |
| --- | --- |
| Health | `/api/v1/health/` |
| Authentication | `/api/v1/auth/` |
| Applicant profiles | `/api/v1/applicants/` |
| Employers and companies | `/api/v1/employers/` |
| Job listings | `/api/v1/jobs/` |
| Resume uploads and parsed data | `/api/v1/resumes/` |
| Matching | `/api/v1/matching/` |
| Recommendations | `/api/v1/recommendations/` |
| Applications and interviews | `/api/v1/applications/` |
| Notifications | `/api/v1/notifications/` |
| Analytics | `/api/v1/analytics/` |

For exact routes and actions, start with the [API URL configuration](AI_JOB_RECOMMENDATION_SYSTEM/backend/config/urls.py) and the URL files in each backend app.

## Project layout

```text
AI_JOB_RECOMMENDATION_SYSTEM/
  backend/
    accounts/       Authentication, users, and permissions
    ai_engine/      Resume parsing, skill extraction, and scoring
    applicants/     Applicant profiles
    employers/      Employer and company profiles
    jobs/           Job listings
    resumes/        Resume upload and parsed data
    matching/       Candidate-job match workflows
    recommendations/ Personalized recommendations
    applications/   Applications and interviews
    notifications/  In-app notifications
    analytics/      Platform and role-specific metrics
    config/         Django settings and API routing
  frontend/
    src/            React app, pages, components, and API services
  docs/             Project and database documentation
```

## Checks

Run these from the repository root:

```powershell
cd AI_JOB_RECOMMENDATION_SYSTEM\backend
python manage.py test

cd ..\frontend
npm run build
```

## Security and privacy

- Keep real credentials and production secrets out of source control.
- The checked-in environment examples contain **development-only** values. Replace them before any non-local deployment.
- Resume files and profile data can contain sensitive personal information; handle them with appropriate access controls and retention policies.
- Matching results should be reviewed by people and evaluated for quality and bias before being used in hiring workflows.

## Contributing

Contributions and suggestions are welcome. Please open an issue to discuss a significant change, or submit a pull request with a concise description and relevant test results.

## Maintainer

**Lidetu Gebeye** · [GitHub](https://github.com/lidetugebeye1212-dotcom)
