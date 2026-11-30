import re
import difflib
from typing import Union
from app.services.semantic_similarity import compute_similarity

TOPIC_ALIASES = {
    "data validation": ["data validation", "validate the data", "validate dataset", "validate the dataset", "validate cleaned data", "validation", "verify the data", "verify dataset", "check data quality"],
    "missing values": ["missing values", "missing data", "null values", "nulls", "incomplete values", "imputation"],
    "duplicates": ["duplicates", "duplicate records", "duplicate rows", "repeated records", "deduplication", "remove duplicates"],
    "outliers": ["outliers", "extreme values", "anomalous values", "abnormal values", "iqr", "z-score"],
    "standardization": ["standardization", "standardize", "standardized", "normalize", "normalization", "inconsistent formats", "format consistency"],
    "inconsistent formats": ["inconsistent formats", "standardize", "standardization", "format consistency", "normalize", "normalization"]
}

FILLER_WORDS = {
    "um", "uh", "umm", "like", "you know", "actually", "basically", 
    "sort of", "kind of", "i mean", "literally", "right"
}

UNCERTAINTY_WORDS = {
    "maybe", "might", "could be", "i guess", "probably", "perhaps", 
    "i'm not sure", "i don't know", "i think", "sort of", "kind of"
}

TRANSITION_WORDS = {
    "first", "second", "third", "however", "therefore", "moreover", 
    "furthermore", "in addition", "for example", "in conclusion", 
    "to summarize", "on the other hand", "consequently", "meanwhile"
}

def _clean_text(text: str) -> str:
    # lowercase and remove punctuation for word analysis
    return re.sub(r'[^\w\s]', '', text.lower())

def score_clarity(text: str, total_words: int, relevance: float) -> float:
    if total_words == 0:
        return 0.0
    
    # Clarity heuristic:
    # - Penalty for sentences that are too long (> 30 words)
    # - Penalty for very short answers (< 10 words)
    
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    if not sentences:
        return 0.0
        
    score = 100.0
    
    # Penalize short answers
    if total_words < 10:
        if relevance < 20:
            score -= 80 # Very harsh penalty if meaningless
        else:
            score -= 10 # Slight penalty for short meaningful answers
    elif total_words < 30:
        score -= 20
        
    long_sentences = sum(1 for s in sentences if len(s.split()) > 30)
    if long_sentences > 0:
        score -= (long_sentences * 10) # 10 pts penalty per long sentence
        
    return max(0.0, min(100.0, score))

def score_structure(text: str, total_words: int, relevance: float) -> float:
    if total_words < 10:
        if relevance < 20:
            return 0.0
        else:
            return 50.0 # Meaningful but short
        
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    score = 50.0 # Base score for structured sentence breakdown
    
    if len(sentences) >= 3:
        score += 20
        
    # Check for transition words
    lower_text = text.lower()
    transitions_used = sum(1 for t in TRANSITION_WORDS if t in lower_text)
    score += min(30.0, transitions_used * 15.0)
    
    return max(0.0, min(100.0, score))

def score_confidence(text: str, total_words: int, relevance: float) -> float:
    # NOTE: This measures "certainty / hedging", not psychological confidence.
    if total_words == 0:
        return 0.0
    if total_words < 10 and relevance < 20:
        return 0.0 # Meaningless answer gets 0 confidence
        
    clean = _clean_text(text)
    words = clean.split()
    
    # Count uncertainty phrases
    uncertainties = 0
    for u in UNCERTAINTY_WORDS:
        if u in clean:
            uncertainties += clean.count(u)
            
    # Calculate penalty
    penalty = (uncertainties / total_words) * 500  # Multiplier for penalty scaling
    
    score = 100.0 - penalty
    return max(0.0, min(100.0, score))

def score_filler(text: str, total_words: int, relevance: float) -> float:
    if total_words == 0:
        return 0.0
    if total_words < 10 and relevance < 20:
        return 0.0 # Meaningless answer gets 0 filler score (cap it)
        
    clean_text_for_filler = text.lower()
    
    # Mask valid uses of "like" so they aren't counted as filler
    valid_like_patterns = [
        r"\btools like\b",
        r"\blanguages like\b",
        r"\bsomething like\b",
        r"\bthings like\b",
        r"\bobjects like\b",
        r"\bprojects like\b",
        r"\bi like\b",
        r"\bwe like\b",
        r"\bthey like\b",
        r"\byou like\b",
        r"\blooks like\b",
        r"\bseems like\b",
        r"\bsounds like\b",
        r"\bfeels like\b"
    ]
    for pattern in valid_like_patterns:
        clean_text_for_filler = re.sub(pattern, "VALID_LIKE_MASK", clean_text_for_filler)
        
    clean = _clean_text(clean_text_for_filler)
    
    fillers = 0
    for f in FILLER_WORDS:
        if f in clean:
            # Need to match exact word for single word fillers to avoid sub-matching
            if len(f.split()) == 1:
                fillers += clean.split().count(f)
            else:
                fillers += clean.count(f)
                
    filler_ratio = fillers / total_words
    # If filler_ratio > 0.1 (10% of words are fillers), score drops significantly
    penalty = filler_ratio * 1000
    
    score = 100.0 - penalty
    return max(0.0, min(100.0, score))

ELEMENT_INDICATORS = {
    "project": ["project", "application", "system", "platform", "developed", "built", "created"],
    "technical_challenge": ["problem", "challenge", "issue", "error", "difficulty", "bottleneck", "failure", "bug"],
    "personal_contribution": ["i implemented", "i developed", "i designed", "i integrated", "i fixed", "i built", "i configured", "my role"],
    "solution": ["solution", "approach", "implemented", "resolved", "optimized", "modified", "configured", "fixed"],
    "result": ["result", "improved", "achieved", "reduced", "increased", "successfully", "accuracy", "outcome"],
    "concept": ["concept", "principle", "idea", "definition", "means", "refers to", "is a"],
    "explanation": ["because", "how it works", "explaining", "therefore", "meaning", "this allows", "which means"],
    "example": ["for example", "instance", "such as", "like", "an example is", "case"],
    "tradeoffs": ["tradeoff", "however", "on the other hand", "disadvantage", "advantage", "pros", "cons", "cost"],
    "comparison": ["compared to", "difference", "whereas", "while", "unlike", "better than"]
}

from typing import Union

import difflib

def _extract_original_content(text: str, question: str) -> tuple[str, float]:
    text_words = re.findall(r'\b\w+\b', text.lower())
    q_words = re.findall(r'\b\w+\b', question.lower())
    
    if not text_words:
        return text, 0.0
        
    sm = difflib.SequenceMatcher(None, text_words, q_words)
    rep_indices = set()
    
    for match in sm.get_matching_blocks():
        i, j, n = match
        if n >= 3:
            for k in range(i, i+n):
                rep_indices.add(k)
                
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    final_original_sentences = []
    
    for s in sentences:
        s_words = re.findall(r'\b\w+\b', s.lower())
        if not s_words:
            continue
            
        s_sm = difflib.SequenceMatcher(None, s_words, q_words)
        s_rep = set()
        for match in s_sm.get_matching_blocks():
            i, j, n = match
            if n >= 3:
                for k in range(i, i+n):
                    s_rep.add(k)
                    
        s_orig = [w for idx, w in enumerate(s_words) if idx not in s_rep]
        if s_orig:
            final_original_sentences.append(" ".join(s_orig))
            
    rep_ratio = len(rep_indices) / len(text_words)
    original_content = " . ".join(final_original_sentences)
    
    return original_content, min(1.0, rep_ratio)

def score_relevance(text: str, question: str, expected_topics: list[str], required_elements: Union[list[str], dict]) -> dict:
    if not text.strip() or not required_elements:
        return {
            "final_relevance": 0.0,
            "semantic_relevance": 0.0,
            "required_element_coverage": 0.0,
            "expected_topic_coverage": 0.0,
            "question_specific_evidence": 0.0,
            "original_answer_evidence": 0.0,
            "question_repetition_ratio": 0.0,
            "matched_topics": [],
            "missing_topics": []
        }
        
    original_content, rep_ratio = _extract_original_content(text, question)
    raw_orig_lower = original_content.lower()
    
    # 1. Score required elements (counts for 20% of relevance)
    elements_matched = 0
    if isinstance(required_elements, dict):
        elements_list = list(required_elements.keys())
        for el_name, indicators in required_elements.items():
            matched = False
            for ind in indicators:
                pattern = r"\b" + re.escape(ind.lower()) + r"s?\b"
                if re.search(pattern, raw_orig_lower):
                    matched = True
                    break
            if not matched:
                if compute_similarity(original_content, el_name) >= 40.0:
                    matched = True
            if matched:
                elements_matched += 1
        elements_score = (elements_matched / len(elements_list)) * 100.0 if elements_list else 0.0
    else:
        for element in required_elements:
            indicators = ELEMENT_INDICATORS.get(element, [element])
            matched = False
            for ind in indicators:
                pattern = r"\b" + re.escape(ind.lower()) + r"\b"
                if re.search(pattern, raw_orig_lower):
                    matched = True
                    break
            if not matched:
                if compute_similarity(original_content, element) >= 40.0:
                    matched = True
            if matched:
                elements_matched += 1
                
        elements_score = (elements_matched / len(required_elements)) * 100.0 if required_elements else 0.0
    
    # 2. Score expected topics (counts for 30% of relevance)
    topics_matched = 0
    matched_topics_list = []
    missing_topics_list = []
    
    if expected_topics:
        for topic in expected_topics:
            aliases = TOPIC_ALIASES.get(topic.lower(), [topic.lower()])
            is_matched = False
            evidence = ""
            
            for s in original_content.split(' . '):
                s_lower = s.lower()
                s_tokens = set(re.findall(r'\b\w+\b', s_lower))
                
                # 1. Exact phrase / alias match
                for alias in aliases:
                    pattern = r"\b" + re.escape(alias) + r"s?\b"
                    if re.search(pattern, s_lower):
                        is_matched = True
                        evidence = s
                        break
                    
                    # 2. Token-aware variant match (skip very short ones to avoid noise)
                    alias_tokens = set(re.findall(r'\b\w+\b', alias))
                    if len(alias_tokens) > 1 and alias_tokens.issubset(s_tokens):
                        is_matched = True
                        evidence = s
                        break
                
                if is_matched:
                    break
                    
                # 3. Semantic similarity fallback
                if compute_similarity(s, topic) >= 40.0:
                    is_matched = True
                    evidence = s
                    break
                        
            if is_matched:
                topics_matched += 1
                matched_topics_list.append({"topic": topic, "evidence": evidence.strip()})
            else:
                missing_topics_list.append(topic)
                
        topics_score = min(100.0, (topics_matched / max(1, len(expected_topics)/2)) * 100.0)
    else:
        topics_score = 0.0
        
    # 3. Semantic similarity (counts for 30% of relevance)
    semantic_score = compute_similarity(original_content, question)
    
    # 4. Original answer evidence (counts for 20% of relevance)
    orig_words_count = len(re.findall(r'\b\w+\b', original_content))
    length_score = min(100.0, orig_words_count * 2.0)
    
    if topics_score == 0 and semantic_score < 20:
        original_answer_evidence = 0.0
    else:
        topic_multiplier = max(0.2, topics_score / 100.0)
        original_answer_evidence = (0.5 * topics_score) + (0.3 * elements_score) + (0.2 * length_score * topic_multiplier)

    
    # 5. Question Repetition Ratio penalty
    penalty = 0.0
    if rep_ratio > 0.4 and original_answer_evidence < 40:
        penalty = rep_ratio * 50.0
    elif rep_ratio > 0.8:
        penalty = 30.0
        
    base_score = (0.20 * semantic_score) + (0.25 * elements_score) + (0.40 * topics_score) + (0.15 * original_answer_evidence)
    final_score = base_score - penalty
    final_relevance = max(0.0, min(100.0, final_score))
    
    return {
        "final_relevance": round(final_relevance, 2),
        "semantic_relevance": round(semantic_score, 2),
        "required_element_coverage": round(elements_score, 2),
        "expected_topic_coverage": round(topics_score, 2),
        "question_specific_evidence": round(elements_score, 2),
        "original_answer_evidence": round(original_answer_evidence, 2),
        "question_repetition_ratio": round(rep_ratio, 2),
        "matched_topics": matched_topics_list,
        "missing_topics": missing_topics_list
    }

def evaluate_interview_answers(attempt_answers: dict, problem_bank) -> dict:
    # Expects attempt_answers = { "question_id": "answer text..." }
    
    total_clarity = 0.0
    total_structure = 0.0
    total_confidence = 0.0
    total_filler = 0.0
    total_relevance = 0.0
    total_questions = len(attempt_answers)
    relevance_metadata = {}
    
    if total_questions == 0:
        return {
            "clarity_score": 0.0,
            "structure_score": 0.0,
            "confidence_score": 0.0,
            "filler_score": 0.0,
            "relevance_score": 0.0,
            "score": 0.0,
            "relevance_metadata": {}
        }
        
    for qid, ans in attempt_answers.items():
        ans_str = str(ans) if ans else ""
        total_words = len(_clean_text(ans_str).split())
        
        problem = problem_bank.get_interview_problem(qid)
        question_text = problem.get("question", "") if problem else ""
        expected = problem.get("expected_topics", []) if problem else []
        required = problem.get("required_elements", []) if problem else []
        
        rel_info = score_relevance(ans_str, question_text, expected, required)
        relevance = rel_info["final_relevance"]
        total_relevance += relevance
        relevance_metadata[qid] = rel_info
        
        total_clarity += score_clarity(ans_str, total_words, relevance)
        total_structure += score_structure(ans_str, total_words, relevance)
        total_confidence += score_confidence(ans_str, total_words, relevance)
        total_filler += score_filler(ans_str, total_words, relevance)
        
    avg_c = total_clarity / total_questions
    avg_s = total_structure / total_questions
    avg_cf = total_confidence / total_questions
    avg_f = total_filler / total_questions
    avg_r = total_relevance / total_questions
    
    communication_score = (0.25 * avg_c) + (0.25 * avg_s) + (0.25 * avg_cf) + (0.25 * avg_f)
    
    if avg_r < 20:
        overall_score = min(30.0, communication_score)
    elif avg_r < 40:
        overall_score = min(50.0, communication_score * 0.60)
    else:
        overall_score = communication_score * (0.40 + 0.60 * (avg_r / 100.0))
    
    return {
        "clarity_score": round(avg_c, 2),
        "structure_score": round(avg_s, 2),
        "confidence_score": round(avg_cf, 2),
        "filler_score": round(avg_f, 2),
        "relevance_score": round(avg_r, 2),
        "score": round(overall_score, 2),
        "relevance_metadata": relevance_metadata
    }
