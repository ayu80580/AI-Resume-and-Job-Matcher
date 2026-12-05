# AI Resume Job Matcher

A full-stack application that matches resumes to job descriptions using AI/ML. Upload a resume and job description to get a match score and identify missing skills.

## Features

- 🎯 **AI-Powered Matching**: Uses sentence transformers for semantic similarity scoring
- 📄 **Multi-Format Support**: PDF, DOCX, DOC, and TXT file uploads
- 🔍 **Skill Extraction**: Automatically extracts technical skills from both documents
- 📊 **Detailed Analysis**: Match score, matched skills, missing skills, and breakdown
- 🐳 **Docker Ready**: Complete containerized deployment with MySQL
- 🎨 **Modern UI**: Clean React frontend with Tailwind CSS

## Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **SQLAlchemy** - ORM for database operations
- **MySQL** - Relational database
- **Sentence Transformers** - Semantic similarity (all-MiniLM-L6-v2)
- **spaCy** - NLP for skill extraction
- **pdfplumber / python-docx** - Document parsing

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Lucide React** - Icons
- **Axios** - HTTP client

### Infrastructure
- **Docker & Docker Compose** - Containerization
- **Nginx** - Reverse proxy for frontend

## Project Structure

```
ai-resume-job-matcher/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Configuration
│   │   ├── db/             # Database session
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   └── services/       # Business logic
│   └── requirements.txt
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   └── types/          # TypeScript types
│   └── package.json
├── ml_model/               # ML model package
│   ├── matcher.py          # Core matching logic
│   └── requirements.txt
├── database/               # Database initialization
│   └── init.sql
├── docker-compose.yml      # Docker orchestration
├── Dockerfile.backend      # Backend container
├── Dockerfile.frontend     # Frontend container
├── .env.example            # Environment variables template
└── .gitignore
```

## Quick Start

### Prerequisites
- Docker & Docker Compose
- OR Python 3.11+, Node.js 20+, MySQL 8.0

### Using Docker (Recommended)

1. Clone the repository:
```bash
git clone <your-repo-url>
cd ai-resume-job-matcher
```

2. Create environment file:
```bash
cp .env.example .env
# Edit .env with your settings
```

3. Start all services:
```bash
docker-compose up -d --build
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Local Development

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp ../.env.example .env
# Edit .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

#### Database
```bash
# Start MySQL (using Docker)
docker run -d --name mysql \
  -e MYSQL_ROOT_PASSWORD=rootpassword \
  -e MYSQL_DATABASE=resume_matcher \
  -e MYSQL_USER=user \
  -e MYSQL_PASSWORD=password \
  -p 3306:3306 \
  mysql:8.0
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/match/text` | Match resume text to job description text |
| POST | `/api/v1/match/files` | Match resume file to job description file |
| GET | `/api/v1/matches` | Get recent match results |
| GET | `/api/v1/matches/{id}` | Get specific match result |

### Example Request (Text)

```bash
curl -X POST "http://localhost:8000/api/v1/match/text" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Python, React, AWS, Docker, PostgreSQL...",
    "job_description_text": "Python, React, AWS, Kubernetes, MongoDB..."
  }'
```

### Example Response

```json
{
  "match_score": 78.5,
  "matched_skills": ["python", "react", "aws", "docker"],
  "missing_skills": ["kubernetes", "mongodb"],
  "resume_skills": ["python", "react", "aws", "docker", "postgresql"],
  "job_skills": ["python", "react", "aws", "kubernetes", "mongodb"],
  "details": {
    "semantic_score": 82.3,
    "keyword_score": 74.1,
    "total_resume_skills": 5,
    "total_job_skills": 5,
    "matched_count": 4,
    "missing_count": 2
  }
}
```

## How It Works

### Skill Extraction
1. Text is extracted from uploaded documents (PDF/DOCX/TXT)
2. A comprehensive skill database (1000+ skills across categories) is used for keyword matching
3. spaCy NLP extracts additional entities and noun phrases
4. Skills are normalized and deduplicated

### Matching Algorithm
1. **Semantic Similarity** (60% weight): Uses sentence transformers to compute cosine similarity between skill embeddings
2. **Keyword Overlap** (40% weight): Jaccard similarity between skill sets
3. **Combined Score**: Weighted average scaled to 0-100%

### Skill Categories
- Programming Languages (30+)
- Frameworks & Libraries (40+)
- Databases (15+)
- Cloud & DevOps (30+)
- Tools & Platforms (25+)
- Concepts & Methodologies (25+)

## Configuration

Key environment variables (see `.env.example`):

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | MySQL connection string | `mysql+pymysql://user:password@localhost:3306/resume_matcher` |
| `ML_MODEL_NAME` | Sentence transformer model | `all-MiniLM-L6-v2` |
| `MAX_FILE_SIZE` | Max upload size (bytes) | `10485760` (10MB) |
| `ALLOWED_EXTENSIONS` | Allowed file types | `.pdf,.docx,.doc,.txt` |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |

## Development

### Running Tests
```bash
# Backend tests
cd backend
pytest

# ML model tests
cd ml_model
python test_matcher.py
```

### Code Style
```bash
# Backend
cd backend
black app/
isort app/
flake8 app/

# Frontend
cd frontend
npm run lint
```

## Deployment

### Production Considerations
1. Update `SECRET_KEY` in `.env`
2. Use strong database passwords
3. Configure proper CORS origins
4. Set up SSL/TLS certificates
5. Use a managed database service
6. Configure logging and monitoring
7. Set up CI/CD pipeline

### Docker Production Build
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

MIT License - feel free to use this project for your portfolio or commercial projects.

## Acknowledgments

- [Sentence Transformers](https://www.sbert.net/) for semantic embeddings
- [spaCy](https://spacy.io/) for NLP
- [FastAPI](https://fastapi.tiangolo.com/) for the backend framework
- [React](https://react.dev/) and [Tailwind CSS](https://tailwindcss.com/) for the frontend