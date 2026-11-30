import re

COMMON_SKILLS = [
    "python", "java", "c++", "javascript", "typescript", "react", "angular",
    "node.js", "express", "spring boot", "fastapi", "sql", "postgresql",
    "mongodb", "mysql", "docker", "kubernetes", "aws", "azure", "gcp",
    "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "spark",
    "hadoop", "git", "github", "kafka", "html", "css", "machine learning",
    "deep learning", "nlp", "generative ai"
]

SECTION_MAPPINGS = {
    "education": ["education", "academic background", "academic qualifications", "educational qualifications", "academics"],
    "skills": ["skills", "technical skills", "technical skills & tools", "core skills", "technologies", "core competencies"],
    "projects": [
        "projects", "academic projects", "personal projects", "key projects", "project experience",
        "technical projects", "relevant projects", "engineering projects", "notable projects", "work projects",
        "project", "academic project", "technical project", "major projects", "major project",
        "college projects", "university projects", "final year project", "capstone project",
        "research projects", "research project", "mini projects", "mini project", "selected projects"
    ],
    "certifications": ["certifications", "certificates", "licenses & certifications", "professional certifications", "certifications & courses"],
    "experience": [
        "experience", "work experience", "professional experience", "internship", "internships",
        "employment", "work history", "industry experience", "industrial training"
    ],
    "achievements": ["achievements", "awards", "honors", "accomplishments", "extracurricular achievements", "achievements & awards", "extra curricular", "extracurricular", "extracurricular activities"],
    "additional": ["additional", "additional information", "additional details", "other information", "other details", "activities"]
}

def extract_features(text: str) -> dict:
    """
    Extracts deterministic features from raw resume text.
    """
    text_lower = text.lower()
    
    # 1. Basic stats
    character_count = len(text)
    words = re.findall(r'\b\w+\b', text)
    word_count = len(words)
    lines = text.split('\n')
    line_count = len(lines)
    
    # 2. Section detection & partitioning
    sections_present = {k: False for k in SECTION_MAPPINGS.keys()}
    section_content = {k: [] for k in SECTION_MAPPINGS.keys()}
    
    current_section = None
    
    for line in lines:
        cleaned_line = re.sub(r'[^a-z ]', '', line.strip().lower()).strip()
        if len(cleaned_line) > 0 and len(cleaned_line) < 40:
            found_section = None
            for section, keywords in SECTION_MAPPINGS.items():
                if cleaned_line in keywords:
                    found_section = section
                    break
            
            if found_section and found_section != current_section:
                current_section = found_section
                sections_present[current_section] = True
                continue
                
        if current_section:
            section_content[current_section].append(line)

    # 3. Process Skills
    detected_skills = []
    for skill in COMMON_SKILLS:
        escaped_skill = re.escape(skill)
        pattern = r'\b' + escaped_skill + r'\b'
        if re.search(pattern, text_lower):
            detected_skills.append(skill.title() if len(skill) > 3 else skill.upper())
            
    # Helper to chunk section lines
    def chunk_lines(chunk_lines_input):
        chunks = []
        current_chunk = []
        for line in chunk_lines_input:
            if not line.strip():
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = []
            else:
                current_chunk.append(line.strip())
        if current_chunk:
            chunks.append(current_chunk)
        return chunks

    def extract_date(text_content):
        date_pattern = r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}|\d{4})\s*(?:-|to|–)\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}|\d{4}|Present|Current)'
        match = re.search(date_pattern, text_content, re.IGNORECASE)
        if match:
            return match.group(0)
        match2 = re.search(r'\b(19\d{2}|20\d{2})\b', text_content)
        if match2:
            return match2.group(0)
        return None

    # Process Projects
    def is_project_title(line, next_line=""):
        stripped = line.strip()
        if not stripped: return False
        
        is_bullet = stripped.startswith(('•', '-', '*', '–', '▪', '►', '➢', '✓', '·'))
        is_numbered = bool(re.match(r'^\d+\.\s+[A-Z]', stripped))
        has_tech_sep = bool(re.search(r'\s[§|]\s', stripped)) or " | " in stripped
        has_date_next = bool(re.search(r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}|\d{4})\s*(?:-|to|–)\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}|\d{4}|Present|Current)', next_line, re.IGNORECASE))
        has_date_current = bool(re.search(r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}|\d{4})\s*(?:-|to|–)\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}|\d{4}|Present|Current)', stripped, re.IGNORECASE))
        has_links = bool(re.search(r'(?i)(github|demo|link|url)', next_line)) and bool(re.search(r'[|/]', next_line))
        is_all_caps = stripped.isupper() and len(stripped) > 4
        
        words = [w for w in stripped.split() if re.search(r'[a-zA-Z]', w)]
        title_case_ratio = sum(1 for w in words if w[0].isupper()) / max(1, len(words)) if words else 0
        
        # A single word can be a title if it contains numbers (e.g. Proj1) or has strong signals
        is_title_case = title_case_ratio > 0.6 and len(words) >= 1 and len(words) <= 8 and not stripped.endswith(('.', ',', ';'))
        
        clean_for_verb = stripped.strip(' \t-•*#–▪►➢✓·')
        starts_with_verb = bool(re.match(r'(?i)^(developed|built|implemented|designed|created|used|worked|integrated|led|managed|collaborated|engineered|description|desc)\b', clean_for_verb))
        
        is_just_links = bool(re.match(r'(?i)^(github|demo|link|url|source code)[\s|/]+(?:github|demo|link|url|source code)?$', stripped))
        
        # If the line itself is just a date, it is NOT a title
        if has_date_current and len(words) <= 3:
            return False
            
        if is_just_links:
            return False
            
        if (is_bullet or is_numbered or has_tech_sep or has_date_next or has_links or is_all_caps or is_title_case) and not starts_with_verb and len(stripped) < 200:
            return True
        return False

    def split_project_lines(lines):
        groups = []
        current = []
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue
            next_line = ""
            for j in range(i + 1, len(lines)):
                if lines[j].strip():
                    next_line = lines[j].strip()
                    break
            
            if current and is_project_title(line, next_line):
                prev_line = current[-1].strip()
                prev_is_bullet = prev_line.startswith(('•', '-', '*', '–', '▪', '►', '➢', '✓', '·'))
                curr_is_bullet = stripped.startswith(('•', '-', '*', '–', '▪', '►', '➢', '✓', '·'))
                
                # If current only has 1 line and both are bullets, maybe each bullet is a project?
                # Usually if previous was bullet and current is bullet and we have > 1 line, it's a list.
                if curr_is_bullet and prev_is_bullet and len(current) > 1:
                    pass # treat as description continuation
                else:
                    groups.append(current)
                    current = []
                    
            current.append(line)
        if current:
            groups.append(current)
        return groups

    projects = []
    
    if sections_present["projects"]:
        proj_lines = section_content["projects"]
        groups = split_project_lines(proj_lines)
            
        for chunk in groups:
            if not chunk: continue
            
            title_idx = 0
            name = chunk[0].strip()
            
            for i, line in enumerate(chunk):
                if is_project_title(line, chunk[i+1] if i+1 < len(chunk) else ""):
                    title_idx = i
                    name = line.strip()
                    break
                    
            name = re.sub(r'^[\d\.\s•\-\*–▪►➢✓·]+', '', name)
            
            explicit_techs = []
            if re.search(r'\s+[§|]\s+', name):
                parts = re.split(r'\s+[§|]\s+', name)
                name = parts[0].strip()
                tech_part = " ".join(parts[1:])
                explicit_techs = [t.strip() for t in re.split(r'[,|]', tech_part) if t.strip()]
            elif " | " in name:
                parts = name.split(" | ")
                name = parts[0].strip()
                explicit_techs = [t.strip() for t in " ".join(parts[1:]).split(",")]
                
            if not name or len(name) < 3: continue
            
            desc_lines = chunk[:title_idx] + chunk[title_idx+1:]
            clean_desc_lines = [re.sub(r'^[\d\.\s•\-\*–▪►➢✓·]+', '', l.strip()) for l in desc_lines]
            desc = " ".join(clean_desc_lines).strip()
            
            if not explicit_techs and len(chunk) > title_idx + 1:
                next_line = chunk[title_idx + 1].strip()
                if " | " in next_line or next_line.count(",") > 2:
                    potential_techs = [t.strip() for t in re.split(r'[,|]', next_line) if t.strip()]
                    if len(potential_techs) > 1 and all(len(t) < 20 for t in potential_techs):
                        explicit_techs = potential_techs
            
            chunk_text = " ".join(chunk).lower()
            techs = [s for s in detected_skills if s.lower() in chunk_text]
            for et in explicit_techs:
                if et.lower() not in [t.lower() for t in techs] and len(et) > 1:
                    techs.append(et)
                    
            projects.append({
                "name": name,
                "description": desc,
                "technologies": list(set(techs))
            })
            
    # Fallback extraction
    if not projects and not sections_present["projects"] and not sections_present["experience"]:
        fallback_groups = chunk_lines(text.split('\n'))
        for chunk in fallback_groups:
            chunk_text = " ".join(chunk).lower()
            verb_count = sum(1 for v in ["developed", "built", "implemented", "designed", "created"] if v in chunk_text)
            term_count = sum(1 for t in ["machine learning model", "web application", "platform", "dashboard", "project"] if t in chunk_text)
            
            if len(chunk) > 1 and (verb_count > 0 and term_count > 0):
                if is_project_title(chunk[0], chunk[1] if len(chunk) > 1 else ""):
                    name = re.sub(r'^[\d\.\s•\-\*–▪►➢✓·]+', '', chunk[0].strip())
                    name = re.split(r'\s+[§|]\s+', name)[0].strip()
                    desc = " ".join([re.sub(r'^[\d\.\s•\-\*–▪►➢✓·]+', '', l.strip()) for l in chunk[1:]])
                    techs = [s for s in detected_skills if s.lower() in chunk_text]
                    if len(name) > 3 and len(desc) > 10:
                        projects.append({
                            "name": name,
                            "description": desc.strip(),
                            "technologies": techs
                        })

    # Process Experience
    experience = []
    if sections_present["experience"]:
        chunks = chunk_lines(section_content["experience"])
        for chunk in chunks:
            if not chunk: continue
            title = chunk[0].lstrip('-*• ')
            company = chunk[1] if len(chunk) > 1 else None
            full_text = " ".join(chunk)
            duration = extract_date(full_text)
            desc_lines = chunk[2:] if len(chunk) > 2 else []
            desc = " ".join([l for l in desc_lines if not (duration and l.strip() == duration)])
            experience.append({
                "title": title,
                "company": company,
                "duration": duration,
                "description": desc
            })

    # Process Certifications
    certifications = []
    if sections_present["certifications"]:
        for chunk in chunk_lines(section_content["certifications"]):
            if not chunk: continue
            name = chunk[0].lstrip('-*• ')
            full_text = " ".join(chunk)
            date = extract_date(full_text)
            issuer = chunk[1] if len(chunk) > 1 else None
            certifications.append({
                "name": name,
                "issuer": issuer,
                "date": date
            })

    # Fallback: find inline certifications like "Certifications: Cert A, Cert B"
    if not certifications:
        cert_inline = re.findall(
            r'(?:certifications?|certificates?)\s*:\s*([^\n]+)',
            text, re.IGNORECASE
        )
        for match in cert_inline:
            # Split on commas
            for cert_name in re.split(r',|;', match):
                cert_name = cert_name.strip().rstrip('\x12 ')
                if cert_name:
                    certifications.append({"name": cert_name, "issuer": None, "date": None})

    # Process Education
    education = []
    if sections_present["education"]:
        for chunk in chunk_lines(section_content["education"]):
            if chunk:
                education.append(" | ".join(chunk))

    # Process Achievements
    achievements = []
    if sections_present["achievements"]:
        for line in section_content["achievements"]:
            l = line.strip().lstrip('-*• ')
            if l:
                achievements.append(l)

    return {
        "word_count": word_count,
        "character_count": character_count,
        "line_count": line_count,
        "section_presence": sections_present,
        "project_count": len(projects),
        "certification_count": len(certifications),
        "experience_count": len(experience),
        "achievement_count": len(achievements),
        
        "education": education,
        "skills": detected_skills,
        "projects": projects,
        "certifications": certifications,
        "experience": experience,
        "achievements": achievements
    }

def calculate_role_skill_overlap(detected_skills: list, target_role: str) -> dict:
    """
    Future foundation for comparing skills against role requirements.
    Currently returns a placeholder response since requirements aren't defined.
    """
    if not target_role:
        return {"status": "not_available", "reason": "No target role specified"}
        
    # Placeholder logic
    return {
        "status": "not_available",
        "reason": "Role requirements configuration not yet implemented",
        "overlap_percentage": 0.0
    }
