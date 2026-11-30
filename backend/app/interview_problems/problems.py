INTERVIEW_PROBLEMS = [
    {
        "id": "int_sd_001",
        "domain": "Software Development",
        "question": "Describe the principles of Object-Oriented Programming and how they improve code maintainability.",
        "expected_topics": [
            "encapsulation",
            "inheritance",
            "polymorphism",
            "abstraction",
            "classes",
            "objects",
            "reusability",
            "maintainability"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "example",
            "tradeoffs"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_sd_002",
        "domain": "Software Development",
        "question": "How do you handle memory management and avoid memory leaks in your preferred programming language?",
        "expected_topics": [
            "garbage collection",
            "memory leak",
            "reference counting",
            "allocation",
            "deallocation",
            "pointers",
            "heap",
            "stack",
            "garbage collector",
            "references",
            "static object",
            "static reference",
            "visualvm",
            "try-with-resources"
        ],
        "required_elements": {
            "memory-management mechanism": ["garbage collection", "allocation", "deallocation", "garbage collector", "managed memory", "reference counting"],
            "memory-leak mechanism": ["unnecessary references", "retained objects", "static objects", "static references", "memory leak"],
            "prevention or handling strategy": ["release references", "avoid retaining", "try-with-resources", "close resources", "manage lifetimes"],
            "diagnostic/tooling or concrete example": ["visualvm", "heap profiling", "profiler", "memory analysis", "jconsole"]
        },
        "difficulty": "medium"
    },
    {
        "id": "int_backend_001",
        "domain": "Backend Development",
        "question": "Explain the differences between REST and GraphQL, and when you would choose one over the other.",
        "expected_topics": [
            "rest",
            "graphql",
            "endpoints",
            "over-fetching",
            "under-fetching",
            "mutations",
            "queries",
            "flexibility",
            "schema"
        ],
        "required_elements": [
            "concept",
            "comparison",
            "example",
            "tradeoffs"
        ],
        "difficulty": "hard"
    },
    {
        "id": "int_backend_002",
        "domain": "Backend Development",
        "question": "Describe strategies for scaling a backend application to handle high traffic.",
        "expected_topics": [
            "load balancing",
            "horizontal scaling",
            "vertical scaling",
            "caching",
            "microservices",
            "database indexing",
            "asynchronous processing",
            "queues"
        ],
        "required_elements": [
            "technical_challenge",
            "solution",
            "explanation",
            "tradeoffs"
        ],
        "difficulty": "hard"
    },
    {
        "id": "int_frontend_001",
        "domain": "Frontend Development",
        "question": "Explain the concept of the Virtual DOM and how it improves rendering performance.",
        "expected_topics": [
            "virtual dom",
            "react",
            "reconciliation",
            "diffing",
            "rendering",
            "performance",
            "real dom",
            "state changes"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "example",
            "result"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_frontend_002",
        "domain": "Frontend Development",
        "question": "How do you ensure your web applications are accessible to all users?",
        "expected_topics": [
            "accessibility",
            "a11y",
            "aria",
            "screen readers",
            "keyboard navigation",
            "color contrast",
            "semantic html",
            "alt text"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "solution",
            "example"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_fs_001",
        "domain": "Full-Stack Development",
        "question": "Describe how you would design and implement a secure authentication system from frontend to backend.",
        "expected_topics": [
            "jwt",
            "cookies",
            "tokens",
            "hashing",
            "bcrypt",
            "https",
            "oauth",
            "sessions",
            "csrf",
            "xss"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "solution",
            "tradeoffs"
        ],
        "difficulty": "hard"
    },
    {
        "id": "int_fs_002",
        "domain": "Full-Stack Development",
        "question": "How do you manage state across a large full-stack application?",
        "expected_topics": [
            "state management",
            "redux",
            "context",
            "database state",
            "caching",
            "synchronization",
            "api",
            "local storage"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "solution",
            "tradeoffs"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_ds_001",
        "domain": "Data Science",
        "question": "Explain the bias-variance tradeoff and how it affects model performance.",
        "expected_topics": [
            "bias",
            "variance",
            "overfitting",
            "underfitting",
            "complexity",
            "training error",
            "test error",
            "generalization"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "tradeoffs",
            "example"
        ],
        "difficulty": "hard"
    },
    {
        "id": "int_da_001",
        "domain": "Data Analytics",
        "question": "How do you approach cleaning and preparing a messy dataset for analysis?",
        "expected_topics": [
            "missing values",
            "outliers",
            "normalization",
            "imputation",
            "duplicates",
            "parsing",
            "data types",
            "eda"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "solution",
            "example"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_aiml_001",
        "domain": "AI / Machine Learning",
        "question": "Explain logistic regression and why it is used for classification.",
        "expected_topics": [
            "classification",
            "sigmoid",
            "probability",
            "decision boundary",
            "linear",
            "threshold",
            "binary",
            "log-odds"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "example",
            "result"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_aiml_002",
        "domain": "AI / Machine Learning",
        "question": "Describe the architecture and purpose of Convolutional Neural Networks (CNNs).",
        "expected_topics": [
            "convolution",
            "pooling",
            "filters",
            "feature extraction",
            "images",
            "spatial",
            "layers",
            "relu"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "example",
            "result"
        ],
        "difficulty": "hard"
    },
    {
        "id": "int_nlp_001",
        "domain": "Generative AI / NLP",
        "question": "Explain the Transformer architecture and the role of the self-attention mechanism.",
        "expected_topics": [
            "transformers",
            "attention",
            "self-attention",
            "query",
            "key",
            "value",
            "parallelization",
            "sequence",
            "context"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "example",
            "result"
        ],
        "difficulty": "hard"
    },
    {
        "id": "int_cloud_001",
        "domain": "Cloud Computing",
        "question": "Describe the differences between IaaS, PaaS, and SaaS, giving examples of each.",
        "expected_topics": [
            "iaas",
            "paas",
            "saas",
            "infrastructure",
            "platform",
            "software",
            "aws",
            "ec2",
            "heroku",
            "managed services"
        ],
        "required_elements": [
            "concept",
            "comparison",
            "example",
            "tradeoffs"
        ],
        "difficulty": "easy"
    },
    {
        "id": "int_devops_001",
        "domain": "DevOps / SRE",
        "question": "What is a CI/CD pipeline and what are the key benefits of implementing one?",
        "expected_topics": [
            "continuous integration",
            "continuous deployment",
            "automation",
            "testing",
            "deployment",
            "github actions",
            "jenkins",
            "pipelines"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "solution",
            "result"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_cyber_001",
        "domain": "Cybersecurity",
        "question": "Explain the principles of least privilege and zero trust architecture.",
        "expected_topics": [
            "least privilege",
            "zero trust",
            "permissions",
            "access control",
            "authentication",
            "authorization",
            "security",
            "boundaries"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "solution",
            "tradeoffs"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_net_001",
        "domain": "Networking / Infrastructure",
        "question": "Describe the TCP/IP model and explain the difference between TCP and UDP.",
        "expected_topics": [
            "tcp",
            "udp",
            "reliable",
            "connection-oriented",
            "connectionless",
            "packets",
            "handshake",
            "layers"
        ],
        "required_elements": [
            "concept",
            "comparison",
            "explanation",
            "tradeoffs"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_qa_001",
        "domain": "Testing / QA",
        "question": "What are the differences between unit, integration, and end-to-end testing?",
        "expected_topics": [
            "unit testing",
            "integration testing",
            "end-to-end",
            "e2e",
            "components",
            "isolation",
            "systems",
            "coverage"
        ],
        "required_elements": [
            "concept",
            "comparison",
            "example",
            "tradeoffs"
        ],
        "difficulty": "easy"
    },
    {
        "id": "int_gen_001",
        "domain": "General",
        "question": "Describe a time when you had to learn a new technology quickly to solve a problem.",
        "expected_topics": [
            "learning",
            "documentation",
            "adaptation",
            "problem solving",
            "challenge",
            "research",
            "implementation"
        ],
        "required_elements": [
            "project",
            "technical_challenge",
            "personal_contribution",
            "solution",
            "result"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_gen_002",
        "domain": "General",
        "question": "How do you handle disagreements with a team member regarding a technical decision?",
        "expected_topics": [
            "communication",
            "collaboration",
            "compromise",
            "data-driven",
            "respect",
            "feedback",
            "discussion"
        ],
        "required_elements": [
            "technical_challenge",
            "personal_contribution",
            "solution",
            "result"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_gen_003",
        "domain": "General",
        "question": "Can you explain a complex technical concept to a non-technical stakeholder?",
        "expected_topics": [
            "analogy",
            "simplicity",
            "communication",
            "jargon",
            "clarity",
            "audience",
            "understanding"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "solution",
            "result"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_gen_004",
        "domain": "General",
        "question": "What strategies do you use to debug an issue when the root cause is not immediately obvious?",
        "expected_topics": [
            "debugging",
            "logs",
            "isolation",
            "reproduction",
            "tools",
            "breakpoints",
            "hypothesis",
            "testing"
        ],
        "required_elements": [
            "technical_challenge",
            "solution",
            "explanation",
            "result"
        ],
        "difficulty": "hard"
    },
    {
        "id": "int_gen_005",
        "domain": "General",
        "question": "Describe your approach to writing clean, maintainable, and readable code.",
        "expected_topics": [
            "clean code",
            "naming conventions",
            "comments",
            "refactoring",
            "dry",
            "solid",
            "readability",
            "modularity"
        ],
        "required_elements": [
            "concept",
            "explanation",
            "example",
            "result"
        ],
        "difficulty": "medium"
    },
    {
        "id": "int_gen_006",
        "domain": "General",
        "question": "Tell me about a project where you solved a difficult technical problem.",
        "expected_topics": [
            "project",
            "technical",
            "problem",
            "solution",
            "result",
            "difficulty"
        ],
        "required_elements": [
            "project",
            "technical_challenge",
            "personal_contribution",
            "solution",
            "result"
        ],
        "difficulty": "medium"
    }
]

import random

def get_interview_questions_for_domain(domain: str, count: int = 5):
    # Filter by exact domain
    domain_qs = [q for q in INTERVIEW_PROBLEMS if q["domain"] == domain]
    
    # If not enough, fill with general tech questions
    general_qs = [q for q in INTERVIEW_PROBLEMS if q["domain"] == "General"]
    
    # Fallback to any if still not enough
    if len(domain_qs) + len(general_qs) < count:
        all_other = [q for q in INTERVIEW_PROBLEMS if q["domain"] not in [domain, "General"]]
        available = domain_qs + general_qs + all_other
    else:
        available = domain_qs + general_qs
        
    # We prioritize domain questions, then general, to reach `count`
    selected = []
    
    random.shuffle(domain_qs)
    selected.extend(domain_qs[:count])
    
    if len(selected) < count:
        random.shuffle(general_qs)
        needed = count - len(selected)
        selected.extend(general_qs[:needed])
        
    if len(selected) < count:
        all_other = [q for q in INTERVIEW_PROBLEMS if q["domain"] not in [domain, "General"]]
        random.shuffle(all_other)
        needed = count - len(selected)
        selected.extend(all_other[:needed])
        
    return selected

def get_interview_problem(problem_id: str):
    for p in INTERVIEW_PROBLEMS:
        if p["id"] == problem_id:
            return p
    return None
