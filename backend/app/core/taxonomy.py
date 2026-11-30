DOMAINS = {
    "Software Development": {
      "roles": ["Software Engineer","Software Developer","Application Developer"],
      "assessment": "coding",
      "skills": [["Java/Python",5],["DSA",5],["OOP",4],["DBMS",4],["SQL",4],["Git",4],["REST APIs",3],["System Design",3],["Communication",3]]
    },
    "Full-Stack Development": {
      "roles": ["Full-Stack Developer","Web Developer","MERN Developer"],
      "assessment": "coding",
      "skills": [["JavaScript",5],["React",4],["Node.js",4],["HTML/CSS",4],["SQL",3],["REST APIs",4],["Git",4],["DSA",3],["Communication",3]]
    },
    "Backend Development": {
      "roles": ["Backend Developer","API Developer","Java Developer"],
      "assessment": "coding",
      "skills": [["Java/Python/Node.js",5],["DSA",4],["DBMS",5],["SQL",5],["REST APIs",5],["System Design",4],["Git",3],["Communication",3]]
    },
    "Frontend Development": {
      "roles": ["Frontend Developer","UI Developer","React Developer"],
      "assessment": "coding",
      "skills": [["JavaScript",5],["React",5],["HTML/CSS",5],["TypeScript",3],["Responsive Design",4],["Git",3],["DSA",2],["Communication",3]]
    },
    "Data Analytics": {
      "roles": ["Data Analyst","Business Analyst","BI Analyst"],
      "assessment": "sql",
      "skills": [["SQL",5],["Excel",4],["Python",4],["Statistics",5],["Power BI",4],["Data Visualization",4],["Communication",4]]
    },
    "Data Science": {
      "roles": ["Data Scientist","Applied Scientist","Data Science Associate"],
      "assessment": "coding",
      "skills": [["Python",5],["Statistics",5],["Machine Learning",5],["SQL",4],["Data Visualization",4],["Deep Learning",3],["Communication",4]]
    },
    "AI / Machine Learning": {
      "roles": ["AI Engineer","ML Engineer","Machine Learning Engineer","Machine Learning Associate"],
      "assessment": "coding",
      "skills": [["Python",5],["Machine Learning",5],["Deep Learning",5],["TensorFlow/PyTorch",5],["SQL",3],["DSA",4],["Docker",3],["Cloud",3],["Communication",4]]
    },
    "Generative AI / NLP": {
      "roles": ["GenAI Engineer","NLP Engineer","LLM Engineer"],
      "assessment": "coding",
      "skills": [["Python",5],["NLP",5],["Transformers",5],["LLM APIs",4],["Prompt Engineering",4],["Deep Learning",4],["Vector Databases",3],["Communication",4]]
    },
    "Data Engineering / Big Data": {
      "roles": ["Data Engineer","Big Data Engineer","ETL Developer"],
      "assessment": "sql",
      "skills": [["SQL",5],["Python",4],["ETL Pipelines",5],["Spark",4],["Data Warehousing",4],["Cloud",3],["Airflow",3],["Communication",3]]
    },
    "Cloud Computing": {
      "roles": ["Cloud Engineer","Cloud Developer","Cloud Support Engineer"],
      "assessment": "quiz",
      "skills": [["AWS/Azure/GCP",5],["Networking Basics",4],["Linux",4],["IAM & Security",4],["Cloud Storage",3],["Scripting",3],["Communication",4]]
    },
    "DevOps / SRE": {
      "roles": ["DevOps Engineer","Site Reliability Engineer","DevOps Associate"],
      "assessment": "quiz",
      "skills": [["CI/CD",5],["Docker",5],["Kubernetes",4],["Linux",4],["Scripting",4],["Cloud",4],["Monitoring Tools",3],["Communication",3]]
    },
    "Cybersecurity": {
      "roles": ["Cybersecurity Analyst","Security Engineer","SOC Analyst"],
      "assessment": "quiz",
      "skills": [["Network Security",5],["SIEM Tools",4],["Vulnerability Assessment",5],["Linux",3],["Cryptography Basics",3],["Incident Response",4],["Communication",4]]
    },
    "Testing / QA": {
      "roles": ["QA Engineer","Automation Test Engineer","SDET"],
      "assessment": "coding",
      "skills": [["Manual Testing",4],["Selenium/Automation",5],["Java/Python",4],["API Testing",4],["Test Case Design",4],["SQL",3],["Communication",3]]
    },
    "Networking / Infrastructure": {
      "roles": ["Network Engineer","System Engineer","Infrastructure Engineer"],
      "assessment": "quiz",
      "skills": [["Networking Protocols",5],["Routing & Switching",5],["Linux/Windows Admin",4],["Cloud",3],["Security Basics",3],["Troubleshooting",4],["Communication",3]]
    },
    "Consulting / Product / Business Technology": {
      "roles": ["Technology Consultant","Product Analyst","Business Consultant"],
      "assessment": "quiz",
      "skills": [["Business Analysis",5],["SQL",3],["Communication",5],["Stakeholder Management",4],["Problem Solving",5],["Presentation Skills",4],["Product Sense",3]]
    }
}

from typing import List, Optional, Set, Tuple

# Comprehensive canonical skill synonym map for standardizing naming differences
# between O*NET, ESCO, resumes, quizzes, and project taxonomies.
CANONICAL_SKILL_SYNONYMS = {
    "DSA": {
        "dsa", "data structures and algorithms", "data structures & algorithms",
        "data structures", "algorithms", "algorithmic problem solving",
        "data structure", "algorithm design", "computer programming",
        "debug software", "ict debugging tools", "develop software prototype",
        "use software libraries", "programming"
    },
    "OOP": {
        "oop", "object oriented programming", "object-oriented programming",
        "object oriented programming paradigm", "object-oriented programming paradigm",
        "object-oriented modelling", "use object-oriented programming",
        "object oriented design", "ood"
    },
    "DBMS": {
        "dbms", "database management systems", "database management system",
        "relational databases", "databases", "database design", "rdbms",
        "database administration", "database architecture"
    },
    "SQL": {
        "sql", "structured query language", "postgresql", "mysql",
        "use query languages", "sqlite", "tsql", "pl/sql", "database querying"
    },
    "REST APIs": {
        "rest apis", "rest api", "restful api", "restful apis",
        "representational state transfer", "api development", "api design",
        "web services", "use an application-specific interface", "microservices"
    },
    "System Design": {
        "system design", "system architecture", "software architecture",
        "systems development life-cycle", "distributed systems",
        "use software design patterns", "software design patterns",
        "high level design", "low level design", "create flowchart diagram"
    },
    "Communication": {
        "communication", "communication skills", "written communication",
        "oral communication", "verbal communication", "interpersonal communication",
        "presentation skills", "stakeholder communication", "reading comprehension",
        "critical thinking", "active learning"
    },
    "Git": {
        "git", "version control", "version control systems",
        "tools for software configuration management", "github", "gitlab", "source control",
        "integrated development environment software", "utilise computer-aided software engineering tools"
    },
    "Java/Python": {
        "java/python", "java", "python", "java (computer programming)",
        "python (computer programming)", "c++", "c#", "golang", "c/c++"
    },
    "Java/Python/Node.js": {
        "java/python/node.js", "java", "python", "node.js", "backend languages"
    },
    "JavaScript": {
        "javascript", "js", "ecmascript", "web programming"
    },
    "TypeScript": {
        "typescript", "ts"
    },
    "React": {
        "react", "react.js", "reactjs", "javascript framework", "frontend frameworks"
    },
    "Node.js": {
        "node.js", "nodejs", "node", "express.js", "backend javascript"
    },
    "HTML/CSS": {
        "html/css", "html", "css", "world wide web consortium standards",
        "style sheet languages", "web markup", "html5", "css3"
    },
    "Responsive Design": {
        "responsive design", "mobile-first design", "responsive web design", "ui styling"
    },
    "Excel": {
        "excel", "microsoft excel", "spreadsheets", "advanced excel"
    },
    "Statistics": {
        "statistics", "statistical analysis", "statistical modeling techniques",
        "quantitative analysis", "probability and statistics", "inferential statistics"
    },
    "Power BI": {
        "power bi", "powerbi", "business intelligence", "bi tools", "data dashboards"
    },
    "Data Visualization": {
        "data visualization", "data visualisation software", "visual presentation techniques",
        "tableau", "data storytelling", "charts and dashboards"
    },
    "Machine Learning": {
        "machine learning", "ml", "utilise machine learning", "data mining",
        "statistical modeling", "supervised learning", "unsupervised learning", "predictive modeling"
    },
    "Artificial Intelligence": {
        "artificial intelligence", "ai", "applied ai", "intelligent agents"
    },
    "Deep Learning": {
        "deep learning", "neural networks", "deep neural networks", "artificial neural networks"
    },
    "TensorFlow/PyTorch": {
        "tensorflow/pytorch", "tensorflow", "pytorch", "deep learning frameworks",
        "keras", "torch"
    },
    "Docker": {
        "docker", "containers", "containerization", "dockerfiles"
    },
    "Kubernetes": {
        "kubernetes", "k8s", "container orchestration"
    },
    "Cloud": {
        "cloud", "cloud computing", "aws", "azure", "gcp", "aws/azure/gcp",
        "cloud storage", "do cloud refactoring", "cloud infrastructure"
    },
    "AWS/Azure/GCP": {
        "aws/azure/gcp", "aws", "azure", "gcp", "cloud platforms", "amazon web services"
    },
    "NLP": {
        "nlp", "natural language processing", "computational linguistics", "text analytics"
    },
    "Transformers": {
        "transformers", "llm", "large language models", "transformer architectures",
        "hugging face", "bert", "gpt"
    },
    "LLM APIs": {
        "llm apis", "prompt engineering", "langchain", "llamaindex", "openai api"
    },
    "Prompt Engineering": {
        "prompt engineering", "few-shot prompting", "in-context learning"
    },
    "Vector Databases": {
        "vector databases", "embeddings", "pinecone", "chromadb", "weaviate", "qdrant"
    },
    "ETL Pipelines": {
        "etl pipelines", "etl", "data engineering", "data pipelines",
        "extract transform load", "data ingestion"
    },
    "Spark": {
        "spark", "apache spark", "big data", "big data processing", "pyspark"
    },
    "Data Warehousing": {
        "data warehousing", "data warehouse", "snowflake", "bigquery", "redshift"
    },
    "Airflow": {
        "airflow", "apache airflow", "workflow orchestration", "data pipelines orchestration"
    },
    "Linux": {
        "linux", "unix", "linux/windows admin", "operating systems", "bash", "shell scripting"
    },
    "Linux/Windows Admin": {
        "linux/windows admin", "system administration", "os management"
    },
    "Networking Basics": {
        "networking basics", "networking protocols", "computer networks",
        "routing & switching", "tcp/ip", "network fundamentals"
    },
    "Networking Protocols": {
        "networking protocols", "routing & switching", "tcp/ip", "dns", "http/https"
    },
    "Routing & Switching": {
        "routing & switching", "cisco", "network configuration"
    },
    "IAM & Security": {
        "iam & security", "identity and access management", "cloud security", "access control"
    },
    "Cloud Storage": {
        "cloud storage", "s3", "blob storage"
    },
    "Scripting": {
        "scripting", "bash scripting", "python scripting", "automation scripts"
    },
    "CI/CD": {
        "ci/cd", "continuous integration", "continuous deployment",
        "jenkins", "gitlab ci", "github actions"
    },
    "Monitoring Tools": {
        "monitoring tools", "prometheus", "grafana", "datadog", "observability"
    },
    "Network Security": {
        "network security", "cybersecurity", "vulnerability assessment",
        "siem tools", "security", "firewalls", "ids/ips"
    },
    "SIEM Tools": {
        "siem tools", "splunk", "security information and event management"
    },
    "Vulnerability Assessment": {
        "vulnerability assessment", "penetration testing", "vulnerability scanning"
    },
    "Cryptography Basics": {
        "cryptography basics", "cryptography", "encryption", "public key infrastructure"
    },
    "Incident Response": {
        "incident response", "security incident handling", "soc procedures"
    },
    "Manual Testing": {
        "manual testing", "test case design", "qa testing", "black box testing"
    },
    "Selenium/Automation": {
        "selenium/automation", "selenium", "automation testing", "test automation",
        "cypress", "playwright"
    },
    "API Testing": {
        "api testing", "postman", "rest-assured", "endpoint testing"
    },
    "Test Case Design": {
        "test case design", "test plan creation", "qa methodologies"
    },
    "Security Basics": {
        "security basics", "information security basics", "cyber hygiene"
    },
    "Troubleshooting": {
        "troubleshooting", "system diagnostics", "issue resolution"
    },
    "Business Analysis": {
        "business analysis", "requirements gathering", "process modeling"
    },
    "Stakeholder Management": {
        "stakeholder management", "client relations", "cross-functional collaboration"
    },
    "Problem Solving": {
        "problem solving", "analytical thinking", "critical thinking"
    },
    "Presentation Skills": {
        "presentation skills", "executive communication", "slide deck preparation"
    },
    "Product Sense": {
        "product sense", "product discovery", "user empathy", "feature prioritization"
    }
}

# Reverse lookup dictionary for fast O(1) synonym resolution
_SYNONYM_LOOKUP = {}
for canonical, synonyms in CANONICAL_SKILL_SYNONYMS.items():
    _SYNONYM_LOOKUP[canonical.lower()] = canonical
    for syn in synonyms:
        _SYNONYM_LOOKUP[syn.lower()] = canonical


def normalize_skill(skill_name: Optional[str]) -> str:
    """
    Standardizes skill variations into canonical domain taxonomy identifiers.
    E.g.: 'data structures and algorithms' -> 'DSA'
          'object-oriented programming'   -> 'OOP'
          'database management systems'   -> 'DBMS'
          'representational state transfer' -> 'REST APIs'
    """
    if not skill_name:
        return "General"
    
    clean = skill_name.strip()
    clean_lower = clean.lower()
    
    # 1. Exact match in reverse lookup table
    if clean_lower in _SYNONYM_LOOKUP:
        return _SYNONYM_LOOKUP[clean_lower]
        
    # 2. Check composite slash/hyphen expressions (e.g. 'Java/Python', 'Data Structures & Algorithms')
    simplified = clean_lower.replace("&", "and").replace("-", " ").strip()
    if simplified in _SYNONYM_LOOKUP:
        return _SYNONYM_LOOKUP[simplified]
        
    for canonical, synonyms in CANONICAL_SKILL_SYNONYMS.items():
        if clean_lower == canonical.lower():
            return canonical
        for syn in synonyms:
            if clean_lower == syn or (len(syn) > 4 and clean_lower == syn):
                return canonical
                
    return clean


def get_domain_for_role(role_name: Optional[str]) -> Optional[str]:
    """
    Identifies the canonical domain for a given target role title.
    E.g.: 'Software Engineer' -> 'Software Development'
          'Data Scientist'    -> 'Data Science'
    """
    if not role_name:
        return None
        
    role_norm = role_name.strip().lower()
    for domain, data in DOMAINS.items():
        if role_norm == domain.lower():
            return domain
        for r in data.get("roles", []):
            if role_norm == r.lower():
                return domain

    # Common aliases
    alias_map = {
        "it": "Software Development",
        "information technology": "Software Development",
        "tech": "Software Development",
        "computer science": "Software Development",
        "software engineering": "Software Development",
        "software": "Software Development",
        "web development": "Full-Stack Development",
        "web dev": "Full-Stack Development",
        "full stack": "Full-Stack Development",
        "data": "Data Analytics",
        "ml": "AI / Machine Learning",
        "ai": "AI / Machine Learning"
    }
    if role_norm in alias_map:
        return alias_map[role_norm]
                
    return None


def get_expected_skills_for_domain(domain_name: str) -> List[Tuple[str, int]]:
    """Returns the list of (skill_name, importance) pairs expected for a domain."""
    domain_data = DOMAINS.get(domain_name)
    if not domain_data:
        # Check alias
        canon = get_domain_for_role(domain_name)
        if canon and canon in DOMAINS:
            domain_data = DOMAINS[canon]
    if not domain_data:
        return []
    return [tuple(s) for s in domain_data.get("skills", [])]


def get_expected_skills_for_role(role_name: str, domain_name: Optional[str] = None) -> List[Tuple[str, int]]:
    """
    Returns the expected canonical skills with weights for a role,
    resolving the appropriate domain by prioritizing specific role over broad domain.
    """
    # 1. Try to resolve via role name
    resolved_domain = get_domain_for_role(role_name)
    # 2. If not resolved, try domain_name
    if not resolved_domain and domain_name:
        if domain_name in DOMAINS:
            resolved_domain = domain_name
        else:
            resolved_domain = get_domain_for_role(domain_name)

    if not resolved_domain or resolved_domain not in DOMAINS:
        return []
    return get_expected_skills_for_domain(resolved_domain)


def is_skill_relevant_for_role(
    skill_name: str,
    role_name: str,
    domain_name: Optional[str] = None
) -> bool:
    """
    Determines if a candidate skill belongs to the expected domain/role curriculum.
    Prevents unrelated occupational benchmark skills (e.g., 'technical drawings',
    'garment grading') from leaking into software or data engineering action pools.
    """
    if not skill_name or not role_name:
        return False
        
    norm_candidate = normalize_skill(skill_name).lower()
    expected = get_expected_skills_for_role(role_name, domain_name)
    
    if not expected and domain_name in DOMAINS:
        expected = get_expected_skills_for_domain(domain_name)
        
    for exp_skill, _ in expected:
        norm_exp = normalize_skill(exp_skill).lower()
        if norm_candidate == norm_exp:
            return True
        # Handle slash combinations like Java/Python
        if "/" in exp_skill:
            sub_skills = [s.strip().lower() for s in exp_skill.split("/")]
            if any(norm_candidate == s or norm_candidate == normalize_skill(s).lower() for s in sub_skills):
                return True
                
    return False
