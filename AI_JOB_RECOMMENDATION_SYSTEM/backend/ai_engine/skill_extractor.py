import re

KNOWN_SKILLS = [
    "Python",
    "Django",
    "Django REST Framework",
    "FastAPI",
    "Flask",
    "JavaScript",
    "TypeScript",
    "React",
    "Node.js",
    "Next.js",
    "HTML",
    "CSS",
    "Tailwind CSS",
    "PostgreSQL",
    "MySQL",
    "SQLite",
    "MongoDB",
    "Redis",
    "Celery",
    "Docker",
    "Kubernetes",
    "AWS",
    "GCP",
    "Azure",
    "Git",
    "Linux",
    "REST API",
    "GraphQL",
    "SQL",
    "NoSQL",
    "Machine Learning",
    "Deep Learning",
    "Natural Language Processing",
    "NLP",
    "Scikit-learn",
    "PyTorch",
    "TensorFlow",
    "Pandas",
    "NumPy",
    "spaCy",
    "Data Analysis",
    "CI/CD",
    "Agile",
    "Scrum",
    "Java",
    "C++",
    "C#",
    "Go",
]


def extract_skills(text: str) -> list[str]:
    """Extract deduplicated skills from text using boundary-aware matching."""
    if not text:
        return []

    found = []
    seen = set()
    for skill in KNOWN_SKILLS:
        pattern = r"(?<![A-Za-z0-9])" + re.escape(skill) + r"(?![A-Za-z0-9])"
        if re.search(pattern, text, flags=re.IGNORECASE):
            key = skill.lower()
            if key not in seen:
                seen.add(key)
                found.append(skill)
    return found
