"""
Core data models for AI Accuracy Audit System
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class IndustryType(Enum):
    """Industry categories"""
    SAAS = "SaaS / Software"
    ECOMMERCE = "E-commerce / Retail"
    PROFESSIONAL_SERVICES = "Professional Services"
    HEALTHCARE = "Healthcare"
    TECHNOLOGY = "Technology"
    FINANCE = "Finance"
    EDUCATION = "Education"
    MANUFACTURING = "Manufacturing"
    DEFAULT = "General"


class AISystemType(Enum):
    """AI systems that can be tested"""
    CHATGPT = "ChatGPT"
    CLAUDE = "Claude"
    GEMINI = "Gemini"
    PERPLEXITY = "Perplexity"
    BING_COPILOT = "Bing Copilot"
    YOU_COM = "You.com"


class QuestionPriority(Enum):
    """Question priority levels"""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


@dataclass
class CompanyProfile:
    """Client company information"""
    company_name: str
    industry: IndustryType
    description: str
    website: Optional[str] = None
    key_products_services: List[str] = field(default_factory=list)
    unique_value_props: List[str] = field(default_factory=list)

    def get_context_string(self) -> str:
        """Generate context string for AI queries"""
        context = f"Company: {self.company_name}\n"
        context += f"Industry: {self.industry.value}\n"
        context += f"Description: {self.description}\n"

        if self.website:
            context += f"Website: {self.website}\n"

        if self.key_products_services:
            context += f"Products/Services: {', '.join(self.key_products_services)}\n"

        if self.unique_value_props:
            context += f"Key Differentiators: {', '.join(self.unique_value_props)}\n"

        return context


@dataclass
class TestQuestion:
    """A test question with expected answer"""
    question: str
    expected_answer: str
    priority: QuestionPriority = QuestionPriority.MEDIUM
    category: str = "General"
    weight: float = 1.0  # Multiplier for scoring

    def __post_init__(self):
        """Adjust weight based on priority"""
        priority_weights = {
            QuestionPriority.CRITICAL: 1.5,
            QuestionPriority.HIGH: 1.25,
            QuestionPriority.MEDIUM: 1.0,
            QuestionPriority.LOW: 0.75
        }
        self.weight = priority_weights.get(self.priority, 1.0)


@dataclass
class AIResponse:
    """Response from an AI system"""
    system: AISystemType
    question: str
    response_text: str
    timestamp: datetime
    response_time_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    sources_cited: List[str] = field(default_factory=list)
    screenshot_path: Optional[str] = None


@dataclass
class AccuracyScore:
    """Accuracy score for a single response"""
    score: float  # 0-100
    factual_errors: List[str] = field(default_factory=list)
    missing_info: List[str] = field(default_factory=list)
    outdated_info: List[str] = field(default_factory=list)
    assessment: str = ""
    semantic_similarity: float = 0.0


@dataclass
class QuestionResult:
    """Complete results for a single question across all systems"""
    question: str
    expected_answer: str
    priority: QuestionPriority
    category: str
    weight: float
    responses: List[AIResponse] = field(default_factory=list)
    scores: Dict[str, AccuracyScore] = field(default_factory=dict)  # system_name -> score
    weighted_average_score: Optional[float] = None
    consistency_score: Optional[float] = None
    issues_summary: List[str] = field(default_factory=list)


@dataclass
class Recommendation:
    """Actionable recommendation from audit"""
    recommendation: str
    priority: str  # "Critical", "High", "Medium", "Low"
    category: str  # e.g., "Content Update", "Website Optimization", etc.
    effort: str  # "Low", "Medium", "High"
    timeline: str  # e.g., "Immediate", "1-2 weeks", "1 month"
    impact: str  # Expected impact description


@dataclass
class GapAnalysis:
    """Analysis of knowledge gaps"""
    common_themes: List[str] = field(default_factory=list)
    root_causes: List[str] = field(default_factory=list)
    quick_wins: List[str] = field(default_factory=list)
    strategic_gaps: List[str] = field(default_factory=list)


@dataclass
class AuditConfiguration:
    """Configuration for an audit"""
    company_profile: CompanyProfile
    test_questions: List[TestQuestion]
    ai_systems_to_test: List[AISystemType]
    accuracy_threshold: float = 80.0
    consistency_runs: int = 1
    include_screenshots: bool = False
    audit_date: datetime = field(default_factory=datetime.now)


@dataclass
class AuditReport:
    """Complete audit report"""
    audit_id: str
    company_profile: CompanyProfile
    audit_date: datetime
    question_results: List[QuestionResult]
    overall_score: Optional[float] = None
    system_scores: Dict[str, float] = field(default_factory=dict)  # system_name -> avg score
    recommendations: List[Recommendation] = field(default_factory=list)
    gap_analysis: Optional[GapAnalysis] = None

    # Statistics
    total_questions_tested: int = 0
    total_responses_collected: int = 0
    critical_issues_count: int = 0
    moderate_issues_count: int = 0
    minor_issues_count: int = 0

    # Historical comparison
    previous_audit_score: Optional[float] = None
    score_improvement: Optional[float] = None

    def calculate_statistics(self):
        """Calculate report statistics"""
        self.total_questions_tested = len(self.question_results)
        self.total_responses_collected = sum(len(qr.responses) for qr in self.question_results)

        # Calculate overall score
        if self.question_results:
            valid_scores = [qr.weighted_average_score for qr in self.question_results
                          if qr.weighted_average_score is not None]
            if valid_scores:
                self.overall_score = sum(valid_scores) / len(valid_scores)

        # Count issues by severity
        for qr in self.question_results:
            score = qr.weighted_average_score or 0
            if score < 60:
                self.critical_issues_count += 1
            elif score < 80:
                self.moderate_issues_count += 1
            elif score < 90:
                self.minor_issues_count += 1

        # Calculate system scores
        system_question_scores: Dict[str, List[float]] = {}
        for qr in self.question_results:
            for system_name, accuracy_score in qr.scores.items():
                if system_name not in system_question_scores:
                    system_question_scores[system_name] = []
                system_question_scores[system_name].append(accuracy_score.score)

        for system_name, scores in system_question_scores.items():
            if scores:
                self.system_scores[system_name] = sum(scores) / len(scores)

        # Calculate improvement if previous score exists
        if self.previous_audit_score and self.overall_score:
            self.score_improvement = self.overall_score - self.previous_audit_score
