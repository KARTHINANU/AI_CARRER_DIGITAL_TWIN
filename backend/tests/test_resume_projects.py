import pytest
from app.services.resume_features import extract_features

def test_resume_three_projects():
    text = """
PROJECTS
Project A
Description 1

Project B
Description 2

Project C
Description 3
    """
    feats = extract_features(text)
    assert feats["project_count"] == 3
    assert len(feats["projects"]) == 3
    assert feats["projects"][0]["name"] == "Project A"
    assert feats["projects"][1]["name"] == "Project B"
    assert feats["projects"][2]["name"] == "Project C"

def test_technical_projects_heading():
    text = """
Technical Projects -
Project 1
Desc
Project 2
Desc
    """
    feats = extract_features(text)
    assert feats["project_count"] == 2
    assert feats["projects"][0]["name"] == "Project 1"
    
def test_academic_projects_heading():
    text = """
Academic Projects:
Proj1
Desc
Proj2
Desc
    """
    feats = extract_features(text)
    assert feats["project_count"] == 2
    
def test_projects_with_bullet_points():
    text = """
Projects
• Bullet Project A
Description for A.
• Bullet Project B
Description for B.
    """
    feats = extract_features(text)
    assert feats["project_count"] == 2
    assert feats["projects"][0]["name"] == "Bullet Project A"
    
def test_projects_with_dates():
    text = """
Projects
Project A
Jan 2026 - Apr 2026
Description
Project B
Aug 2025 - Dec 2025
Description
    """
    feats = extract_features(text)
    assert feats["project_count"] == 2
    assert feats["projects"][0]["name"] == "Project A"
    
def test_projects_with_tech_stack():
    text = """
Projects
Project A | Python | FastAPI
Desc
Project B § React § Node.js
Desc
    """
    feats = extract_features(text)
    assert feats["project_count"] == 2
    assert "Python" in feats["projects"][0]["technologies"]
    
def test_resume_with_no_projects():
    text = """
Education
B.S. Computer Science

Experience
Software Engineer at Tech Inc.
    """
    feats = extract_features(text)
    assert feats["project_count"] == 0
    assert len(feats["projects"]) == 0
    
def test_project_stops_before_education():
    text = """
Projects
Project A
Desc
Education
B.S. Computer Science
    """
    feats = extract_features(text)
    assert feats["project_count"] == 1
    assert "B.S. Computer Science" not in feats["projects"][0]["description"]
    
def test_multiple_projects_multiline_descriptions():
    text = """
Projects
Project A
Desc line 1
Desc line 2
Desc line 3

Project B
Desc line 1 for B
Desc line 2 for B
    """
    feats = extract_features(text)
    assert feats["project_count"] == 2
    assert "Desc line 3" in feats["projects"][0]["description"]
    assert "Desc line 2 for B" in feats["projects"][1]["description"]

def test_resume_project_with_links():
    text = """
Projects
AI Chatbot
Demo | GitHub
Built an AI chatbot using LLMs.
    """
    feats = extract_features(text)
    assert feats["project_count"] == 1
    assert feats["projects"][0]["name"] == "AI Chatbot"
    assert "Built an AI chatbot" in feats["projects"][0]["description"]
