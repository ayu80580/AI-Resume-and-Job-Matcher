"""
AI Resume-Job Matcher ML Model
Extracts skills from resume and job description, computes match score and missing skills.
"""

import re
import json
from typing import List, Dict, Set, Tuple, Optional
from dataclasses import dataclass
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import spacy
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import pdfplumber
from docx import Document
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)


@dataclass
class MatchResult:
    """Result of resume-job matching."""
    match_score: float
    missing_skills: List[str]
    matched_skills: List[str]
    resume_skills: List[str]
    job_skills: List[str]
    details: Dict


class SkillExtractor:
    """Extracts skills from text using NLP techniques."""
    
    # Common technical skills database (can be extended)
    TECH_SKILLS = {
        'programming_languages': [
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust',
            'ruby', 'php', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'shell',
            'bash', 'powershell', 'sql', 'html', 'css', 'dart', 'lua', 'haskell',
            'clojure', 'elixir', 'erlang', 'f#', 'groovy', 'julia', 'objective-c'
        ],
        'frameworks_libraries': [
            'react', 'angular', 'vue', 'svelte', 'next.js', 'nuxt', 'express', 'fastapi',
            'django', 'flask', 'spring', 'spring boot', 'node.js', 'nestjs', 'koa',
            'hapi', 'gin', 'echo', 'fiber', 'actix', 'rocket', 'warp', 'axum',
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
            'matplotlib', 'seaborn', 'plotly', 'opencv', 'spacy', 'nltk', 'huggingface',
            'transformers', 'langchain', 'llama-index', 'openai', 'anthropic',
            'pytest', 'jest', 'mocha', 'cypress', 'playwright', 'selenium', 'junit',
            'testng', 'mockito', 'vitest', 'testing-library'
        ],
        'databases': [
            'mysql', 'postgresql', 'mongodb', 'redis', 'sqlite', 'oracle', 'sql server',
            'cassandra', 'dynamodb', 'firebase', 'supabase', 'planetscale', 'cockroachdb',
            'mariadb', 'neo4j', 'elasticsearch', 'influxdb', 'timescaledb'
        ],
        'cloud_devops': [
            'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'k8s',
            'terraform', 'ansible', 'jenkins', 'gitlab ci', 'github actions', 'circleci',
            'travis ci', 'argo', 'flux', 'helm', 'prometheus', 'grafana', 'datadog',
            'new relic', 'splunk', 'elk', 'efk', 'istio', 'linkerd', 'consul', 'vault',
            'nomad', 'packer', 'vagrant', 'linux', 'bash', 'nginx', 'apache', 'haproxy'
        ],
        'tools_platforms': [
            'git', 'github', 'gitlab', 'bitbucket', 'jira', 'confluence', 'notion',
            'slack', 'teams', 'figma', 'sketch', 'adobe xd', 'zeplin', 'storybook',
            'webpack', 'vite', 'rollup', 'esbuild', 'babel', 'eslint', 'prettier',
            'husky', 'lint-staged', 'commitlint', 'docker-compose', 'make', 'cmake',
            'gradle', 'maven', 'npm', 'yarn', 'pnpm', 'bun', 'poetry', 'pipenv'
        ],
        'concepts_methodologies': [
            'microservices', 'monolithic', 'serverless', 'event-driven', 'rest', 'graphql',
            'grpc', 'websocket', 'message queue', 'kafka', 'rabbitmq', 'redis pub/sub',
            'agile', 'scrum', 'kanban', 'waterfall', 'devops', 'ci/cd', 'tdd', 'bdd',
            'ddd', 'clean architecture', 'hexagonal architecture', 'cqrs', 'event sourcing',
            'design patterns', 'solid', 'dry', 'kiss', 'yagni', 'oop', 'functional programming',
            'reactive programming', 'async', 'multithreading', 'concurrency', 'distributed systems',
            'scalability', 'high availability', 'load balancing', 'caching', 'database design',
            'api design', 'security', 'authentication', 'authorization', 'oauth', 'jwt', 'sso'
        ]
    }
    
    def __init__(self):
        self.nlp = None
        self.stop_words = set(stopwords.words('english'))
        self._load_spacy()
        self._flatten_skills()
    
    def _load_spacy(self):
        """Load spaCy model."""
        try:
            self.nlp = spacy.load('en_core_web_sm')
        except OSError:
            logger.warning("spaCy model not found. Run: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def _flatten_skills(self):
        """Flatten all skills into a single set for quick lookup."""
        self.all_skills = set()
        for category, skills in self.TECH_SKILLS.items():
            for skill in skills:
                self.all_skills.add(skill.lower())
        # Add variations
        self.skill_variations = {
            'js': 'javascript',
            'ts': 'typescript',
            'py': 'python',
            'k8s': 'kubernetes',
            'ci/cd': 'ci cd',
            'ml': 'machine learning',
            'ai': 'artificial intelligence',
            'dl': 'deep learning',
            'nlp': 'natural language processing',
            'cv': 'computer vision',
            'ui/ux': 'ui ux',
            'frontend': 'front end',
            'backend': 'back end',
            'fullstack': 'full stack',
        }
    
    def extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills from text using keyword matching and NLP."""
        text_lower = text.lower()
        found_skills = set()
        
        # Direct keyword matching
        for skill in self.all_skills:
            if skill in text_lower:
                found_skills.add(skill)
        
        # Check variations
        for var, canonical in self.skill_variations.items():
            if var in text_lower:
                found_skills.add(canonical)
        
        # NLP-based extraction if spaCy is available
        if self.nlp:
            doc = self.nlp(text)
            # Extract noun phrases and entities that might be skills
            for chunk in doc.noun_chunks:
                chunk_text = chunk.text.lower().strip()
                if chunk_text in self.all_skills:
                    found_skills.add(chunk_text)
            
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PRODUCT', 'GPE']:
                    ent_text = ent.text.lower().strip()
                    if ent_text in self.all_skills:
                        found_skills.add(ent_text)
        
        return sorted(list(found_skills))
    
    def extract_skills_advanced(self, text: str) -> List[str]:
        """Advanced skill extraction using sentence transformers for semantic matching."""
        # This would use embeddings to find semantically similar skills
        # For now, return basic extraction
        return self.extract_skills_from_text(text)


class ResumeParser:
    """Parses resume files (PDF, DOCX) to extract text."""
    
    @staticmethod
    def parse_pdf(file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.error(f"Error parsing PDF: {e}")
        return text
    
    @staticmethod
    def parse_docx(file_path: str) -> str:
        """Extract text from DOCX file."""
        text = ""
        try:
            doc = Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + "\n"
        except Exception as e:
            logger.error(f"Error parsing DOCX: {e}")
        return text
    
    @staticmethod
    def parse_text(file_path: str) -> str:
        """Extract text from plain text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error parsing text file: {e}")
            return ""
    
    @classmethod
    def parse(cls, file_path: str) -> str:
        """Parse file based on extension."""
        ext = file_path.lower().split('.')[-1]
        if ext == 'pdf':
            return cls.parse_pdf(file_path)
        elif ext in ['docx', 'doc']:
            return cls.parse_docx(file_path)
        elif ext in ['txt', 'md']:
            return cls.parse_text(file_path)
        else:
            logger.warning(f"Unsupported file format: {ext}")
            return ""


class ResumeJobMatcher:
    """Main class for matching resumes to job descriptions."""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize the matcher.
        
        Args:
            model_name: Sentence transformer model for semantic similarity
        """
        self.skill_extractor = SkillExtractor()
        self.embedder = SentenceTransformer(model_name)
        self.skill_embeddings_cache = {}
    
    def _get_skill_embeddings(self, skills: List[str]) -> np.ndarray:
        """Get embeddings for a list of skills, using cache."""
        embeddings = []
        for skill in skills:
            if skill not in self.skill_embeddings_cache:
                self.skill_embeddings_cache[skill] = self.embedder.encode(skill)
            embeddings.append(self.skill_embeddings_cache[skill])
        return np.array(embeddings)
    
    def _compute_semantic_similarity(self, resume_skills: List[str], job_skills: List[str]) -> float:
        """Compute semantic similarity between resume and job skills."""
        if not resume_skills or not job_skills:
            return 0.0
        
        resume_embeddings = self._get_skill_embeddings(resume_skills)
        job_embeddings = self._get_skill_embeddings(job_skills)
        
        # Compute pairwise cosine similarity
        similarities = cosine_similarity(resume_embeddings, job_embeddings)
        
        # For each job skill, find the best matching resume skill
        max_similarities = np.max(similarities, axis=0)
        
        # Average of best matches
        return float(np.mean(max_similarities))
    
    def _compute_keyword_overlap(self, resume_skills: List[str], job_skills: List[str]) -> float:
        """Compute keyword-based overlap (Jaccard similarity)."""
        if not job_skills:
            return 0.0
        
        resume_set = set(resume_skills)
        job_set = set(job_skills)
        
        intersection = resume_set & job_set
        union = resume_set | job_set
        
        return len(intersection) / len(union) if union else 0.0
    
    def match(self, resume_text: str, job_description: str) -> MatchResult:
        """
        Match resume to job description.
        
        Args:
            resume_text: Text content of resume
            job_description: Text content of job description
            
        Returns:
            MatchResult with score, missing skills, and details
        """
        # Extract skills
        resume_skills = self.skill_extractor.extract_skills_from_text(resume_text)
        job_skills = self.skill_extractor.extract_skills_from_text(job_description)
        
        # Compute scores
        semantic_score = self._compute_semantic_similarity(resume_skills, job_skills)
        keyword_score = self._compute_keyword_overlap(resume_skills, job_skills)
        
        # Combined score (weighted)
        match_score = (semantic_score * 0.6 + keyword_score * 0.4) * 100
        
        # Find missing skills
        resume_skill_set = set(resume_skills)
        job_skill_set = set(job_skills)
        missing_skills = sorted(list(job_skill_set - resume_skill_set))
        matched_skills = sorted(list(job_skill_set & resume_skill_set))
        
        return MatchResult(
            match_score=round(match_score, 2),
            missing_skills=missing_skills,
            matched_skills=matched_skills,
            resume_skills=resume_skills,
            job_skills=job_skills,
            details={
                'semantic_score': round(semantic_score * 100, 2),
                'keyword_score': round(keyword_score * 100, 2),
                'total_resume_skills': len(resume_skills),
                'total_job_skills': len(job_skills),
                'matched_count': len(matched_skills),
                'missing_count': len(missing_skills)
            }
        )
    
    def match_from_files(self, resume_path: str, job_description_path: str) -> MatchResult:
        """Match resume file to job description file."""
        resume_text = ResumeParser.parse(resume_path)
        job_description = ResumeParser.parse(job_description_path)
        return self.match(resume_text, job_description)


def main():
    """Demo usage."""
    matcher = ResumeJobMatcher()
    
    # Sample resume and job description
    sample_resume = """
    John Doe
    Software Engineer
    
    SKILLS:
    - Programming: Python, JavaScript, TypeScript, Java, SQL
    - Frameworks: React, Node.js, Express, FastAPI, Django
    - Databases: PostgreSQL, MongoDB, Redis
    - Cloud: AWS, Docker, Kubernetes, Terraform
    - Tools: Git, GitHub, GitLab CI/CD, Jenkins
    - Concepts: Microservices, REST APIs, GraphQL, Agile, TDD
    
    EXPERIENCE:
    - Senior Software Engineer at TechCorp (2021-Present)
    - Built scalable microservices using Python and Go
    - Implemented CI/CD pipelines with GitLab
    - Designed database schemas for high-traffic applications
    """
    
    sample_job = """
    Senior Full Stack Engineer
    
    REQUIREMENTS:
    - Strong proficiency in Python, JavaScript/TypeScript
    - Experience with React and Node.js
    - Knowledge of PostgreSQL, Redis
    - Experience with AWS, Docker, Kubernetes
    - Familiarity with CI/CD pipelines
    - Understanding of microservices architecture
    - Experience with GraphQL is a plus
    - Knowledge of machine learning is a plus
    
    NICE TO HAVE:
    - Go/Rust experience
    - Terraform/Infrastructure as Code
    - Event-driven systems
    """
    
    result = matcher.match(sample_resume, sample_job)
    
    print(f"Match Score: {result.match_score}%")
    print(f"Matched Skills: {result.matched_skills}")
    print(f"Missing Skills: {result.missing_skills}")
    print(f"Details: {result.details}")


if __name__ == '__main__':
    main()