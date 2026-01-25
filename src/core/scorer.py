"""
Accuracy Scoring Engine
Uses Claude to evaluate AI responses for accuracy, completeness, and quality
"""

import ast
import re
import logging
from typing import Dict, List, Optional
from anthropic import Anthropic

from src.core.models import (
    AccuracyScore, AIResponse, QuestionResult, TestQuestion, GapAnalysis, Recommendation
)
from src.config.settings import (
    ANTHROPIC_API_KEY, PRIMARY_MODEL, ANALYSIS_PROMPTS,
    SEMANTIC_SIMILARITY_WEIGHT, FACTUAL_ACCURACY_WEIGHT
)

logger = logging.getLogger(__name__)


class AccuracyScorer:
    """Evaluates AI responses for accuracy"""

    def __init__(self):
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY required for scoring")

        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.embedding_model = None  # Lazy load

    def _get_embedding_model(self):
        """Lazy load the embedding model"""
        if self.embedding_model is None:
            logger.info("Loading semantic similarity model...")
            # Lazy import heavy ML libraries only when needed
            from sentence_transformers import SentenceTransformer
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        return self.embedding_model

    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts using embeddings"""
        # Lazy import heavy ML libraries
        from sklearn.metrics.pairwise import cosine_similarity

        model = self._get_embedding_model()

        # Generate embeddings
        embeddings = model.encode([text1, text2])

        # Calculate cosine similarity
        similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]

        # Convert to 0-1 range
        return float(similarity)

    def _parse_claude_response(self, response_text: str) -> Dict:
        """Parse Claude's dictionary response"""
        try:
            # Remove markdown code blocks if present
            clean_text = re.sub(r'```python\n?|```\n?', '', response_text).strip()

            # Try to evaluate as Python dict
            result = ast.literal_eval(clean_text)

            if not isinstance(result, dict):
                raise ValueError("Response is not a dictionary")

            return result

        except Exception as e:
            logger.error(f"Error parsing Claude response: {e}")
            logger.debug(f"Response text: {response_text[:200]}...")

            # Return default structure
            return {
                "score": 50,
                "factual_errors": ["Unable to parse AI analysis"],
                "missing_info": [],
                "outdated_info": [],
                "assessment": "Parsing error occurred during analysis"
            }

    def score_response(self, question: str, expected_answer: str,
                      ai_response: str) -> AccuracyScore:
        """
        Score a single AI response against the expected answer
        Combines semantic similarity with AI-based factual analysis
        """

        # Calculate semantic similarity
        semantic_sim = self.calculate_semantic_similarity(expected_answer, ai_response)

        # Get AI-based factual analysis
        prompt = ANALYSIS_PROMPTS["accuracy_scorer"].format(
            question=question,
            expected_answer=expected_answer,
            ai_response=ai_response
        )

        try:
            message = self.client.messages.create(
                model=PRIMARY_MODEL,
                max_tokens=2048,
                temperature=0.3,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            analysis = self._parse_claude_response(message.content[0].text)

            # Combine scores: semantic similarity + factual accuracy
            factual_score = analysis.get("score", 50)

            # Weighted combination
            combined_score = (
                semantic_sim * 100 * SEMANTIC_SIMILARITY_WEIGHT +
                factual_score * FACTUAL_ACCURACY_WEIGHT
            )

            logger.info(f"Scored response: {combined_score:.2f} (semantic: {semantic_sim:.3f}, factual: {factual_score})")

            return AccuracyScore(
                score=round(combined_score, 2),
                factual_errors=analysis.get("factual_errors", []),
                missing_info=analysis.get("missing_info", []),
                outdated_info=analysis.get("outdated_info", []),
                assessment=analysis.get("assessment", ""),
                semantic_similarity=round(semantic_sim, 3)
            )

        except Exception as e:
            logger.error(f"Error scoring response: {e}")

            # Fallback to semantic similarity only
            return AccuracyScore(
                score=round(semantic_sim * 100, 2),
                factual_errors=[f"Error during analysis: {str(e)}"],
                missing_info=[],
                outdated_info=[],
                assessment="Score based on semantic similarity only due to analysis error",
                semantic_similarity=round(semantic_sim, 3)
            )

    def analyze_consistency(self, question: str, expected_answer: str,
                          system_name: str, responses: List[str]) -> Dict:
        """Analyze consistency across multiple responses from the same system"""

        if len(responses) <= 1:
            return {
                "consistency_score": 100,
                "variance_points": [],
                "reliability": "Single response - consistency not applicable"
            }

        # Calculate pairwise similarity
        similarities = []
        for i in range(len(responses)):
            for j in range(i + 1, len(responses)):
                sim = self.calculate_semantic_similarity(responses[i], responses[j])
                similarities.append(sim)

        avg_similarity = np.mean(similarities) if similarities else 1.0
        consistency_score = round(avg_similarity * 100, 2)

        # Get AI analysis
        responses_formatted = "\n\n".join([
            f"Response {i+1}:\n{resp}"
            for i, resp in enumerate(responses)
        ])

        prompt = ANALYSIS_PROMPTS["consistency_analyzer"].format(
            question=question,
            expected_answer=expected_answer,
            system_name=system_name,
            responses=responses_formatted
        )

        try:
            message = self.client.messages.create(
                model=PRIMARY_MODEL,
                max_tokens=1024,
                temperature=0.3,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            analysis = self._parse_claude_response(message.content[0].text)

            # Use AI's consistency score if available, otherwise use calculated
            return {
                "consistency_score": analysis.get("consistency_score", consistency_score),
                "variance_points": analysis.get("variance_points", []),
                "reliability": analysis.get("reliability", "")
            }

        except Exception as e:
            logger.error(f"Error analyzing consistency: {e}")
            return {
                "consistency_score": consistency_score,
                "variance_points": [f"Analysis error: {str(e)}"],
                "reliability": f"Consistency based on semantic similarity ({consistency_score}%)"
            }

    def score_question_result(self, test_question: TestQuestion,
                            all_responses: Dict[str, List[AIResponse]]) -> QuestionResult:
        """
        Score all responses for a single question
        Returns complete QuestionResult with scores for each system
        """

        result = QuestionResult(
            question=test_question.question,
            expected_answer=test_question.expected_answer,
            priority=test_question.priority,
            category=test_question.category,
            weight=test_question.weight,
            responses=[],
            scores={},
            issues_summary=[]
        )

        all_scores = []

        for system_type, responses in all_responses.items():
            system_name = system_type.value

            # Add all responses to result
            result.responses.extend(responses)

            # Score each response
            response_scores = []
            for response in responses:
                # Skip error or simulated responses
                if "error" in response.metadata.get("error", "").lower() or \
                   response.metadata.get("simulated", False):
                    logger.warning(f"Skipping {system_name} response due to error or simulation")
                    continue

                score = self.score_response(
                    test_question.question,
                    test_question.expected_answer,
                    response.response_text
                )
                response_scores.append(score)

            if not response_scores:
                logger.warning(f"No valid responses to score for {system_name}")
                continue

            # Calculate average score for this system
            avg_score = np.mean([s.score for s in response_scores])

            # Analyze consistency if multiple responses
            if len(responses) > 1 and len([r for r in responses if not r.metadata.get("error")]) > 1:
                valid_response_texts = [r.response_text for r in responses
                                       if not r.metadata.get("error") and not r.metadata.get("simulated")]
                if len(valid_response_texts) > 1:
                    consistency = self.analyze_consistency(
                        test_question.question,
                        test_question.expected_answer,
                        system_name,
                        valid_response_texts
                    )
                    result.consistency_score = consistency["consistency_score"]

            # Store the best (highest) score for this system
            best_score = max(response_scores, key=lambda s: s.score)
            result.scores[system_name] = best_score

            all_scores.append(avg_score)

            # Collect issues
            for score in response_scores:
                if score.factual_errors:
                    result.issues_summary.extend([
                        f"[{system_name}] {error}" for error in score.factual_errors
                    ])
                if score.outdated_info:
                    result.issues_summary.extend([
                        f"[{system_name}] Outdated: {info}" for info in score.outdated_info
                    ])

        # Calculate weighted average across all systems
        if all_scores:
            result.weighted_average_score = round(
                np.mean(all_scores) * test_question.weight, 2
            )

        return result


class ReportAnalyzer:
    """Analyzes complete audit results to generate insights and recommendations"""

    def __init__(self):
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY required for analysis")

        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)

    def _parse_claude_response(self, response_text: str):
        """Parse Claude's response (dict or list)"""
        try:
            clean_text = re.sub(r'```python\n?|```\n?', '', response_text).strip()
            return ast.literal_eval(clean_text)
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return {} if '{' in response_text else []

    def generate_recommendations(self, company_name: str, industry: str,
                                overall_score: float,
                                question_results: List[QuestionResult]) -> List[Recommendation]:
        """Generate actionable recommendations based on audit results"""

        # Prepare issues summary
        low_score_questions = [
            qr for qr in question_results
            if qr.weighted_average_score and qr.weighted_average_score < 70
        ]

        issues_summary = "\n".join([
            f"- {qr.question} (Score: {qr.weighted_average_score}%): {', '.join(qr.issues_summary[:3])}"
            for qr in low_score_questions[:10]  # Top 10 issues
        ])

        if not issues_summary:
            issues_summary = "No significant issues found."

        prompt = ANALYSIS_PROMPTS["recommendation_generator"].format(
            company_name=company_name,
            industry=industry,
            overall_score=overall_score,
            issues_summary=issues_summary
        )

        try:
            message = self.client.messages.create(
                model=PRIMARY_MODEL,
                max_tokens=2048,
                temperature=0.5,
                messages=[{"role": "user", "content": prompt}]
            )

            recommendations_data = self._parse_claude_response(message.content[0].text)

            if isinstance(recommendations_data, list):
                recommendations = []
                for rec_data in recommendations_data:
                    rec = Recommendation(
                        recommendation=rec_data.get("recommendation", ""),
                        priority=rec_data.get("priority", "Medium"),
                        category=rec_data.get("category", "General"),
                        effort=rec_data.get("effort", "Medium"),
                        timeline=rec_data.get("timeline", "TBD"),
                        impact=rec_data.get("impact", "")
                    )
                    recommendations.append(rec)
                return recommendations
            else:
                logger.warning("Recommendations not in expected format")
                return []

        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return []

    def analyze_gaps(self, company_name: str,
                    question_results: List[QuestionResult]) -> Optional[GapAnalysis]:
        """Analyze gaps in AI knowledge"""

        low_score_questions = [
            f"{qr.question} (Score: {qr.weighted_average_score}%)"
            for qr in question_results
            if qr.weighted_average_score and qr.weighted_average_score < 70
        ]

        if not low_score_questions:
            return GapAnalysis(
                common_themes=["No significant gaps identified"],
                root_causes=["AI systems have accurate information"],
                quick_wins=["Maintain current information quality"],
                strategic_gaps=[]
            )

        low_score_summary = "\n".join(low_score_questions[:15])

        prompt = ANALYSIS_PROMPTS["gap_analyzer"].format(
            company_name=company_name,
            low_score_questions=low_score_summary
        )

        try:
            message = self.client.messages.create(
                model=PRIMARY_MODEL,
                max_tokens=1536,
                temperature=0.4,
                messages=[{"role": "user", "content": prompt}]
            )

            analysis = self._parse_claude_response(message.content[0].text)

            return GapAnalysis(
                common_themes=analysis.get("common_themes", []),
                root_causes=analysis.get("root_causes", []),
                quick_wins=analysis.get("quick_wins", []),
                strategic_gaps=analysis.get("strategic_gaps", [])
            )

        except Exception as e:
            logger.error(f"Error analyzing gaps: {e}")
            return None
