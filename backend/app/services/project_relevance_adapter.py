def calculate_project_cert_relevance(domain_data: dict, projects: list, certifications: list) -> float:
    """
    Calculates the P (Projects + Certifications) score based on role/domain relevance.
    P conceptually combines:
    - Average relevance of projects (weighted 70%)
    - Average relevance of certifications (weighted 30%)
    """
    if not domain_data:
        return 0.0
        
    domain_skills = {ds[0].lower(): ds[1] for ds in domain_data.get("skills", [])}
    if not domain_skills:
        return 0.0

    # 1. Evaluate Projects
    project_scores = []
    for proj in (projects or []):
        techs = [t.lower() for t in proj.get("technologies", [])]
        name = proj.get("name", "").lower()
        desc = proj.get("description", "").lower()
        
        relevance_score = 0.0
        max_possible = 0.0
        
        # Check alignment with domain taxonomy skills
        for skill_name, importance in domain_skills.items():
            max_possible += importance
            
            # handle variants like 'Java/Python'
            sub_skills = [s.strip() for s in skill_name.split('/')]
            matched = False
            for sub in sub_skills:
                if sub in techs or sub in name or sub in desc:
                    matched = True
                    break
                    
            if matched:
                relevance_score += importance
                
        # Normalize project score to 0-100
        proj_score = (relevance_score / max_possible * 100) if max_possible > 0 else 0
        
        # Boost for having description and explicitly parsed tech
        if len(desc) > 30:
            proj_score += 10
        if len(techs) >= 2:
            proj_score += 10
            
        project_scores.append(min(100.0, proj_score))

    avg_project_score = sum(project_scores) / len(project_scores) if project_scores else 0.0

    # 2. Evaluate Certifications
    cert_scores = []
    for cert in (certifications or []):
        name = cert.get("name", "").lower()
        
        relevance_score = 0.0
        max_possible = 0.0
        
        for skill_name, importance in domain_skills.items():
            max_possible += importance
            sub_skills = [s.strip() for s in skill_name.split('/')]
            matched = False
            for sub in sub_skills:
                if sub in name:
                    matched = True
                    break
            if matched:
                relevance_score += importance
                
        cert_score = (relevance_score / max_possible * 100) if max_possible > 0 else 0
        cert_scores.append(min(100.0, cert_score))
        
    avg_cert_score = sum(cert_scores) / len(cert_scores) if cert_scores else 0.0

    # 3. Combine them
    if not project_scores and not cert_scores:
        return 0.0
    elif not cert_scores:
        # If no certs, projects make up the whole score
        return min(100.0, avg_project_score)
    elif not project_scores:
        # If no projects, certs make up the whole score
        return min(100.0, avg_cert_score)
        
    final_p = (avg_project_score * 0.70) + (avg_cert_score * 0.30)
    return min(100.0, final_p)

def calculate_project_cert_relevance_with_breakdown(domain_data: dict, projects: list, certifications: list) -> tuple[float, list[str]]:
    if not domain_data:
        return 0.0, ["No target domain data found."]
        
    domain_skills = {ds[0].lower(): ds[1] for ds in domain_data.get("skills", [])}
    if not domain_skills:
        return 0.0, ["No skills defined for this domain."]

    breakdown = []
    
    # 1. Evaluate Projects
    project_scores = []
    for i, proj in enumerate(projects or []):
        techs = [t.lower() for t in proj.get("technologies", [])]
        name = proj.get("name", f"Project {i+1}").lower()
        desc = proj.get("description", "").lower()
        
        relevance_score = 0.0
        max_possible = 0.0
        matched_skills = []
        
        for skill_name, importance in domain_skills.items():
            max_possible += importance
            sub_skills = [s.strip() for s in skill_name.split('/')]
            matched = False
            for sub in sub_skills:
                if sub in techs or sub in name or sub in desc:
                    matched = True
                    break
            if matched:
                relevance_score += importance
                matched_skills.append(skill_name)
                
        proj_score = (relevance_score / max_possible * 100) if max_possible > 0 else 0
        if len(desc) > 30: proj_score += 10
        if len(techs) >= 2: proj_score += 10
        proj_score = min(100.0, proj_score)
        project_scores.append(proj_score)
        
        if matched_skills:
            breakdown.append(f"✓ '{proj.get('name', f'Project {i+1}')}' matched domain skills: {', '.join(matched_skills)} ({proj_score:.0f}/100)")
        else:
            breakdown.append(f"✗ '{proj.get('name', f'Project {i+1}')}' lacked relevance to {domain_data.get('domain', 'target domain')} ({proj_score:.0f}/100)")

    avg_project_score = sum(project_scores) / len(project_scores) if project_scores else 0.0

    # 2. Evaluate Certifications
    cert_scores = []
    for i, cert in enumerate(certifications or []):
        name = cert.get("name", f"Cert {i+1}").lower()
        relevance_score = 0.0
        max_possible = 0.0
        matched_skills = []
        
        for skill_name, importance in domain_skills.items():
            max_possible += importance
            sub_skills = [s.strip() for s in skill_name.split('/')]
            matched = False
            for sub in sub_skills:
                if sub in name:
                    matched = True
                    break
            if matched:
                relevance_score += importance
                matched_skills.append(skill_name)
                
        cert_score = (relevance_score / max_possible * 100) if max_possible > 0 else 0
        cert_score = min(100.0, cert_score)
        cert_scores.append(cert_score)
        
        if matched_skills:
            breakdown.append(f"✓ Cert '{cert.get('name', f'Cert {i+1}')}' matched domain skills: {', '.join(matched_skills)} ({cert_score:.0f}/100)")
        else:
            breakdown.append(f"✗ Cert '{cert.get('name', f'Cert {i+1}')}' lacked relevance ({cert_score:.0f}/100)")
            
    avg_cert_score = sum(cert_scores) / len(cert_scores) if cert_scores else 0.0

    if not project_scores and not cert_scores:
        breakdown.append("✗ No projects or certifications provided.")
        return 0.0, breakdown
    elif not cert_scores:
        breakdown.append(f"ℹ No certs provided. Projects count for 100% of P score. (Final P = {avg_project_score:.0f})")
        return min(100.0, avg_project_score), breakdown
    elif not project_scores:
        breakdown.append(f"ℹ No projects provided. Certs count for 100% of P score. (Final P = {avg_cert_score:.0f})")
        return min(100.0, avg_cert_score), breakdown
        
    final_p = (avg_project_score * 0.70) + (avg_cert_score * 0.30)
    breakdown.append(f"ℹ Projects avg ({avg_project_score:.0f}) × 70% + Certs avg ({avg_cert_score:.0f}) × 30% = {final_p:.0f}")
    return min(100.0, final_p), breakdown
