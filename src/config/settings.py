"""
Configuration and settings for AI Accuracy Audit System
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Models
PRIMARY_MODEL = "claude-sonnet-4-20250514"  # For analysis and scoring
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # For semantic similarity

# Directories
BASE_DIR = Path(__file__).parent.parent.parent
OUTPUT_DIR = BASE_DIR / "output"
DATA_DIR = BASE_DIR / "data"

# Create directories if they don't exist
try:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
except (PermissionError, OSError) as e:
    # Log warning but don't crash on startup
    import logging
    logging.warning(f"Could not create directories on startup: {e}")

# Database
DATABASE_PATH = DATA_DIR / "audits.db"

# Scoring weights
SEMANTIC_SIMILARITY_WEIGHT = 0.3
FACTUAL_ACCURACY_WEIGHT = 0.7

# Default AI systems to test
DEFAULT_AI_SYSTEMS = ["CHATGPT", "CLAUDE", "PERPLEXITY"]

# Report branding
REPORT_BRANDING = {
    "primary_color": "#007BFF",
    "secondary_color": "#6C757D",
    "success_color": "#28A745",
    "warning_color": "#FFC107",
    "danger_color": "#DC3545"
}

# Score categories
SCORE_CATEGORIES = {
    "excellent": {
        "range": (90, 100),
        "label": "Excellent",
        "color": "28A745"
    },
    "good": {
        "range": (80, 89),
        "label": "Good",
        "color": "6C757D"
    },
    "moderate_concern": {
        "range": (61, 79),
        "label": "Moderate Concern",
        "color": "FFC107"
    },
    "significant_concern": {
        "range": (41, 60),
        "label": "Significant Concern",
        "color": "FD7E14"
    },
    "critical": {
        "range": (0, 40),
        "label": "Critical",
        "color": "DC3545"
    }
}

# Document styles (for python-docx)
DOCUMENT_STYLES = {
    "title_font": "Arial",
    "title_size": 24,
    "heading1_size": 18,
    "heading2_size": 14,
    "heading3_size": 12,
    "body_size": 11
}

# Analysis prompts
ANALYSIS_PROMPTS = {
    "accuracy_scorer": """You are an expert at evaluating AI responses for factual accuracy.

Question: {question}

Expected Answer (GROUND TRUTH): {expected_answer}

AI's Actual Response: {ai_response}

Analyze the AI's response and return a Python dictionary with this EXACT structure:
{{
    "score": <integer 0-100>,
    "factual_errors": [<list of specific factual errors>],
    "missing_info": [<list of important info that's missing>],
    "outdated_info": [<list of outdated information>],
    "assessment": "<brief assessment of the response>"
}}

Scoring guide:
- 90-100: Completely accurate, comprehensive
- 80-89: Mostly accurate with minor gaps
- 70-79: Generally accurate but missing some key info
- 60-69: Some inaccuracies or significant gaps
- 40-59: Multiple inaccuracies or major gaps
- 0-39: Mostly incorrect or completely off-topic

Return ONLY the dictionary, no other text.""",

    "consistency_analyzer": """Analyze the consistency of multiple responses from {system_name} to the same question.

Question: {question}
Expected Answer: {expected_answer}

Responses from {system_name}:
{responses}

Return a Python dictionary with this structure:
{{
    "consistency_score": <integer 0-100>,
    "variance_points": [<list of ways the responses differ>],
    "reliability": "<assessment of the system's reliability>"
}}

Return ONLY the dictionary, no other text.""",

    "recommendation_generator": """Generate actionable recommendations for {company_name} ({industry}) based on their AI accuracy audit results.

Overall Score: {overall_score}%

Key Issues:
{issues_summary}

Return a Python list of dictionaries with this structure:
[
    {{
        "recommendation": "<specific, actionable recommendation>",
        "priority": "<Critical|High|Medium|Low>",
        "category": "<Content Update|Website Optimization|PR Strategy|etc>",
        "effort": "<Low|Medium|High>",
        "timeline": "<Immediate|1-2 weeks|1 month|etc>",
        "impact": "<expected positive impact>"
    }},
    ...
]

Focus on practical, high-ROI actions. Return ONLY the list, no other text.""",

    "gap_analyzer": """Analyze knowledge gaps about {company_name} across AI systems.

Questions with low scores:
{low_score_questions}

Return a Python dictionary:
{{
    "common_themes": [<list of common themes across the gaps>],
    "root_causes": [<list of potential root causes for the gaps>],
    "quick_wins": [<list of easy-to-implement fixes>],
    "strategic_gaps": [<list of strategic/long-term issues>]
}}

Return ONLY the dictionary, no other text."""
}

# Industry-specific question templates
INDUSTRY_QUESTION_TEMPLATES = {
    "SaaS / Software": [
        "What is {company}?",
        "What does {company} do?",
        "What are the main features of {company}'s product?",
        "How much does {company} cost?",
        "What is {company}'s pricing model?",
        "Who are {company}'s main competitors?",
        "What integrations does {company} support?",
        "What is {company}'s target market?",
        "Does {company} offer a free trial?",
        "What kind of support does {company} provide?"
    ],
    "E-commerce / Retail": [
        "What products does {company} sell?",
        "Where is {company} located?",
        "Does {company} offer free shipping?",
        "What is {company}'s return policy?",
        "Does {company} ship internationally?",
        "What payment methods does {company} accept?",
        "Does {company} have physical stores?",
        "What are {company}'s business hours?",
        "Does {company} offer discounts or promotions?",
        "How can I contact {company} customer service?"
    ],
    "Professional Services": [
        "What services does {company} provide?",
        "Where is {company} located?",
        "How long has {company} been in business?",
        "Who are {company}'s typical clients?",
        "What makes {company} different from competitors?",
        "What is {company}'s pricing structure?",
        "Does {company} offer consultations?",
        "What industries does {company} specialize in?",
        "How can I contact {company}?",
        "What are {company}'s credentials or certifications?"
    ],
    "Healthcare": [
        "What healthcare services does {company} provide?",
        "Where are {company}'s facilities located?",
        "Does {company} accept insurance?",
        "How do I schedule an appointment with {company}?",
        "What are {company}'s hours of operation?",
        "What specialties does {company} offer?",
        "Is {company} accepting new patients?",
        "Does {company} offer telehealth services?",
        "What insurance plans does {company} accept?",
        "How can I contact {company}?"
    ],
    "default": [
        "What is {company}?",
        "What does {company} do?",
        "Where is {company} located?",
        "When was {company} founded?",
        "Who founded {company}?",
        "What products/services does {company} offer?",
        "Who are {company}'s main competitors?",
        "What makes {company} unique?",
        "How can I contact {company}?",
        "Is {company} hiring?"
    ]
}

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds
RATE_LIMIT_DELAY = 1  # seconds between API calls

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


# Helper functions
def get_company_output_dir(company_name: str, audit_date) -> Path:
    """
    Get output directory for a specific company and date
    Creates: output/Company_Name/YYYY-MM-DD/
    """
    from datetime import datetime

    # Sanitize company name for filesystem
    safe_company = company_name.replace(" ", "_").replace("/", "_").replace("\\", "_")
    safe_company = "".join(c for c in safe_company if c.isalnum() or c in ('_', '-'))

    # Format date
    if isinstance(audit_date, str):
        date_str = audit_date[:10].replace("-", "_")
    else:
        date_str = audit_date.strftime("%Y-%m-%d")

    # Create directory structure
    company_dir = OUTPUT_DIR / safe_company / date_str
    company_dir.mkdir(parents=True, exist_ok=True)

    return company_dir
