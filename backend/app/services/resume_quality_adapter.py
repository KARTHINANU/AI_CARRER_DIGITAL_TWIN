def calculate_rule_based_quality(features: dict) -> float:
    """
    Adapter to calculate a transparent 0-100 Resume Quality (R) score based on structural and completeness features.
    This replaces raw volume counting with quality markers.
    
    Features contributing to R:
    1. Section Completeness (40%): Presence of essential sections (education, skills, projects, experience).
    2. Readability & Structure (30%): Optimal word count (not too sparse, not too dense) and average words per line.
    3. Additional Professional Sections (30%): Presence of achievements and certifications (showing extra effort).
    """
    if not features:
        return 0.0
        
    score = 0.0
    
    # 1. Section Completeness (40 points max)
    sections = features.get("section_presence", {})
    essential = ["education", "skills", "projects", "experience"]
    for sect in essential:
        if sections.get(sect, False):
            score += 10.0
            
    # 2. Readability & Structure (30 points max)
    word_count = features.get("word_count", 0)
    line_count = features.get("line_count", 0)
    
    # Optimal length: A good resume usually has between 200 and 800 words.
    if 200 <= word_count <= 800:
        score += 15.0
    elif 100 <= word_count < 200 or 800 < word_count <= 1000:
        score += 10.0
    elif word_count > 0:
        score += 5.0
        
    # Density: words per line (readable list-style resumes usually average 5-15 words per line)
    if line_count > 0:
        wpl = word_count / line_count
        if 5 <= wpl <= 20:
            score += 15.0
        elif 3 <= wpl < 5 or 20 < wpl <= 25:
            score += 10.0
        else:
            score += 5.0
            
    # 3. Additional Professional Sections (30 points max)
    if sections.get("certifications", False):
        score += 15.0
    if sections.get("achievements", False):
        score += 15.0
        
    return min(100.0, score)

def calculate_rule_based_quality_with_breakdown(features: dict) -> tuple[float, list[str]]:
    if not features:
        return 0.0, ["No features extracted."]
        
    score = 0.0
    breakdown = []
    
    # 1. Section Completeness (40 points max)
    sections = features.get("section_presence", {})
    essential = ["education", "skills", "projects", "experience"]
    for sect in essential:
        if sections.get(sect, False):
            score += 10.0
            breakdown.append(f"✓ Included '{sect}' section (+10)")
        else:
            breakdown.append(f"✗ Missing '{sect}' section (0/10)")
            
    # 2. Readability & Structure (30 points max)
    word_count = features.get("word_count", 0)
    line_count = features.get("line_count", 0)
    
    if 200 <= word_count <= 800:
        score += 15.0
        breakdown.append(f"✓ Optimal length: {word_count} words (+15)")
    elif 100 <= word_count < 200 or 800 < word_count <= 1000:
        score += 10.0
        breakdown.append(f"⚠ Sub-optimal length: {word_count} words (+10)")
    elif word_count > 0:
        score += 5.0
        breakdown.append(f"✗ Poor length: {word_count} words (+5)")
        
    if line_count > 0:
        wpl = word_count / line_count
        if 5 <= wpl <= 20:
            score += 15.0
            breakdown.append(f"✓ Optimal density: {wpl:.1f} words/line (+15)")
        elif 3 <= wpl < 5 or 20 < wpl <= 25:
            score += 10.0
            breakdown.append(f"⚠ Sub-optimal density: {wpl:.1f} words/line (+10)")
        else:
            score += 5.0
            breakdown.append(f"✗ Poor density: {wpl:.1f} words/line (+5)")
            
    # 3. Additional Professional Sections (30 points max)
    if sections.get("certifications", False):
        score += 15.0
        breakdown.append(f"✓ Included 'certifications' section (+15)")
    if sections.get("achievements", False):
        score += 15.0
        breakdown.append(f"✓ Included 'achievements' section (+15)")
        
    return min(100.0, score), breakdown
