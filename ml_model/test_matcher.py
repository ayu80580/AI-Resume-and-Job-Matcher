"""Test script for the Resume-Job Matcher."""

from matcher import ResumeJobMatcher


def test_basic_matching():
    """Test basic matching functionality."""
    matcher = ResumeJobMatcher()
    
    resume = """
    Jane Smith
    Full Stack Developer
    
    Technical Skills:
    - Languages: Python, JavaScript, TypeScript, Java, SQL
    - Frontend: React, Redux, HTML5, CSS3, Tailwind CSS
    - Backend: Node.js, Express, FastAPI, Django
    - Databases: PostgreSQL, MySQL, MongoDB, Redis
    - Cloud/DevOps: AWS, Docker, Kubernetes, GitHub Actions
    - Testing: Jest, PyTest, Cypress
    
    Experience:
    - Senior Developer at Acme Corp (2020-Present)
      * Built microservices using Python and Node.js
      * Implemented CI/CD pipelines
      * Designed RESTful APIs and GraphQL endpoints
    """
    
    job_description = """
    Senior Full Stack Engineer
    
    Required Skills:
    - Python, JavaScript/TypeScript
    - React, Node.js
    - PostgreSQL, Redis
    - AWS, Docker, Kubernetes
    - CI/CD (GitHub Actions/Jenkins)
    - Microservices architecture
    - REST APIs, GraphQL
    
    Preferred Skills:
    - Go or Rust
    - Terraform
    - Machine Learning basics
    - Event-driven systems (Kafka, RabbitMQ)
    """
    
    result = matcher.match(resume, job_description)
    
    print("=" * 60)
    print("RESUME-JOB MATCH RESULT")
    print("=" * 60)
    print(f"Match Score: {result.match_score}%")
    print(f"\nMatched Skills ({len(result.matched_skills)}):")
    for skill in result.matched_skills:
        print(f"  ✓ {skill}")
    print(f"\nMissing Skills ({len(result.missing_skills)}):")
    for skill in result.missing_skills:
        print(f"  ✗ {skill}")
    print(f"\nAll Resume Skills ({len(result.resume_skills)}):")
    for skill in result.resume_skills:
        print(f"  - {skill}")
    print(f"\nAll Job Skills ({len(result.job_skills)}):")
    for skill in result.job_skills:
        print(f"  - {skill}")
    print("\nDetails:")
    for key, value in result.details.items():
        print(f"  {key}: {value}")

    # Assertions for testing
    assert result.match_score > 0, "Match score should be positive"
    assert len(result.matched_skills) > 0, "Should have matched skills"
    assert isinstance(result.missing_skills, list)
    assert isinstance(result.matched_skills, list)

    print("\n✓ All tests passed!")


def test_edge_cases():
    """Test edge cases."""
    matcher = ResumeJobMatcher()
    
    # Empty resume
    result = matcher.match("", "Python, JavaScript, React")
    assert result.match_score == 0
    assert len(result.matched_skills) == 0

    # Empty job description
    result = matcher.match("Python, JavaScript, React", "")
    assert result.match_score == 0
    assert len(result.missing_skills) == 0

    # No overlap
    result = matcher.match("Python, Django", "Java, Spring, Hibernate")
    assert result.match_score < 50

    print("✓ Edge case tests passed!")


if __name__ == '__main__':
    test_basic_matching()
    test_edge_cases()
    print("\n✅ All tests completed successfully!")