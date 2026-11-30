from app.services.resume_features import extract_features

def test_extract_all_sections():
    text = """
    EDUCATION
    B.S. Computer Science
    
    SKILLS
    Python, Java, React, SQL
    
    PROJECTS
    My Cool App
    Built with React and Python
    
    CERTIFICATIONS
    AWS Certified
    Amazon
    2023
    
    EXPERIENCE
    Software Engineer
    Tech Co
    Jan 2021 - Present
    Built an API.
    
    ACHIEVEMENTS
    First place in Hackathon
    """
    res = extract_features(text)
    assert res["section_presence"]["education"] is True
    assert res["section_presence"]["skills"] is True
    assert res["section_presence"]["projects"] is True
    assert res["section_presence"]["certifications"] is True
    assert res["section_presence"]["experience"] is True
    assert res["section_presence"]["achievements"] is True
    
    assert res["project_count"] == 1
    assert "React" in res["projects"][0]["technologies"]
    assert res["certification_count"] == 1
    assert res["experience_count"] == 1
    assert res["achievement_count"] == 1

def test_extract_alternative_headings():
    text = """
    Academic Qualifications
    B.S. CS
    
    Core Skills
    Python, SQL
    
    Academic Projects
    School Project
    Did stuff with Python
    
    Professional Certifications
    Google Data Analytics
    
    Work Experience
    Intern
    Some Corp
    2022
    
    Awards
    Dean's List
    """
    res = extract_features(text)
    assert res["section_presence"]["education"] is True
    assert res["section_presence"]["skills"] is True
    assert res["section_presence"]["projects"] is True
    assert res["section_presence"]["certifications"] is True
    assert res["section_presence"]["experience"] is True
    assert res["section_presence"]["achievements"] is True

def test_skills_no_projects():
    text = """
    EDUCATION
    B.S.
    
    SKILLS
    Python, Docker, SQL
    """
    res = extract_features(text)
    assert res["section_presence"]["skills"] is True
    assert res["section_presence"]["projects"] is False
    assert res["project_count"] == 0
    assert len(res["skills"]) > 0

def test_projects_no_certifications():
    text = """
    PROJECTS
    Test Project
    Test description
    """
    res = extract_features(text)
    assert res["section_presence"]["projects"] is True
    assert res["section_presence"]["certifications"] is False
    assert res["certification_count"] == 0
    assert res["project_count"] == 1

def test_no_recognized_sections():
    text = """
    Hello, this is my resume.
    I am a developer.
    I love coding.
    """
    res = extract_features(text)
    for section, presence in res["section_presence"].items():
        assert presence is False
    assert res["project_count"] == 0
    assert res["experience_count"] == 0
