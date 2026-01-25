"""
Core Audit Engine
Orchestrates the complete AI accuracy audit process
"""

import asyncio
import uuid
import logging
from datetime import datetime
from typing import List, Dict, Optional
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from src.core.models import (
    AuditConfiguration, AuditReport, QuestionResult, AISystemType
)
from src.testers.ai_testers import MultiSystemTester
from src.core.scorer import AccuracyScorer, ReportAnalyzer
from src.core.database import AuditDatabase

logger = logging.getLogger(__name__)
console = Console()


class AuditEngine:
    """Main engine for conducting AI accuracy audits"""

    def __init__(self):
        self.scorer = None  # Lazy initialize
        self.analyzer = None  # Lazy initialize
        self.database = AuditDatabase()

    def _ensure_initialized(self):
        """Lazy initialize scorer and analyzer"""
        if self.scorer is None:
            self.scorer = AccuracyScorer()
        if self.analyzer is None:
            self.analyzer = ReportAnalyzer()

    async def run_audit(self, config: AuditConfiguration) -> AuditReport:
        """
        Execute complete audit workflow
        Returns: AuditReport with all results
        """
        # Initialize scorer and analyzer on first use
        self._ensure_initialized()

        logger.info(f"Starting audit for {config.company_profile.company_name}")
        console.print(f"\n[bold cyan]Starting Audit for {config.company_profile.company_name}[/bold cyan]\n")

        # Generate audit ID
        audit_id = f"AUDIT-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8]}"

        # Get company context for AI queries
        company_context = config.company_profile.get_context_string()

        # Initialize multi-system tester
        tester = MultiSystemTester(config.ai_systems_to_test)

        # Run tests with progress bar
        console.print("[yellow]Testing AI systems...[/yellow]")

        total_tests = len(config.test_questions) * len(config.ai_systems_to_test) * config.consistency_runs

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        ) as progress:

            task = progress.add_task(
                f"Testing {len(config.test_questions)} questions across {len(config.ai_systems_to_test)} AI systems...",
                total=len(config.test_questions)
            )

            question_results: List[QuestionResult] = []

            for i, test_question in enumerate(config.test_questions, 1):
                logger.info(f"Testing question {i}/{len(config.test_questions)}: {test_question.question}")

                # Test this question across all AI systems
                try:
                    responses_by_system = await tester.test_question(
                        question=test_question.question,
                        context=company_context,
                        runs_per_system=config.consistency_runs
                    )

                    # Score the responses
                    question_result = self.scorer.score_question_result(
                        test_question, responses_by_system
                    )

                    question_results.append(question_result)

                except Exception as e:
                    logger.error(f"Error testing question: {test_question.question}: {e}")
                    console.print(f"[red]Error testing question: {test_question.question[:50]}...[/red]")

                progress.update(task, advance=1)

        console.print("[green]✓ Testing complete![/green]\n")

        # Analyze results
        console.print("[yellow]Analyzing results and generating recommendations...[/yellow]")

        # Calculate overall statistics
        overall_score = None
        if question_results:
            valid_scores = [qr.weighted_average_score for qr in question_results
                          if qr.weighted_average_score is not None]
            if valid_scores:
                overall_score = sum(valid_scores) / len(valid_scores)

        logger.info(f"Overall accuracy score: {overall_score:.2f}%")

        # Generate recommendations
        recommendations = []
        if overall_score is not None:
            try:
                recommendations = self.analyzer.generate_recommendations(
                    company_name=config.company_profile.company_name,
                    industry=config.company_profile.industry.value,
                    overall_score=overall_score,
                    question_results=question_results
                )
                logger.info(f"Generated {len(recommendations)} recommendations")
            except Exception as e:
                logger.error(f"Error generating recommendations: {e}")
                console.print(f"[yellow]Warning: Could not generate recommendations[/yellow]")

        # Analyze gaps
        gap_analysis = None
        try:
            gap_analysis = self.analyzer.analyze_gaps(
                company_name=config.company_profile.company_name,
                question_results=question_results
            )
            logger.info("Gap analysis complete")
        except Exception as e:
            logger.error(f"Error analyzing gaps: {e}")
            console.print(f"[yellow]Warning: Could not analyze gaps[/yellow]")

        # Get previous audit score for comparison
        previous_score = self.database.get_previous_audit_score(
            config.company_profile.company_name
        )

        # Create audit report
        report = AuditReport(
            audit_id=audit_id,
            company_profile=config.company_profile,
            audit_date=config.audit_date,
            question_results=question_results,
            recommendations=recommendations,
            gap_analysis=gap_analysis,
            previous_audit_score=previous_score
        )

        # Calculate all statistics
        report.calculate_statistics()

        logger.info(f"Audit complete: {audit_id}")
        logger.info(f"Overall score: {report.overall_score:.2f}%")
        logger.info(f"Critical issues: {report.critical_issues_count}")
        logger.info(f"Moderate issues: {report.moderate_issues_count}")
        logger.info(f"Minor issues: {report.minor_issues_count}")

        # Save to database
        try:
            self.database.save_audit(report)
            console.print("[green]✓ Audit saved to database[/green]")
        except Exception as e:
            logger.error(f"Error saving audit to database: {e}")
            console.print(f"[yellow]Warning: Could not save audit to database[/yellow]")

        console.print(f"\n[bold green]Audit Complete: {audit_id}[/bold green]")
        console.print(f"[bold]Overall Score: {report.overall_score:.1f}%[/bold]\n")

        return report

    def get_client_history(self, company_name: str) -> List[Dict]:
        """Get audit history for a client"""
        return self.database.get_client_audits(company_name)

    def get_audit(self, audit_id: str) -> Optional[Dict]:
        """Get a specific audit by ID"""
        return self.database.get_audit_by_id(audit_id)

    def list_all_clients(self) -> List[Dict]:
        """List all clients with audit summaries"""
        return self.database.list_clients()

    def get_statistics(self) -> Dict:
        """Get overall audit statistics"""
        return self.database.get_audit_stats()

    def compare_audits(self, audit_id1: str, audit_id2: str) -> Dict:
        """Compare two audits"""
        audit1 = self.database.get_audit_by_id(audit_id1)
        audit2 = self.database.get_audit_by_id(audit_id2)

        if not audit1 or not audit2:
            raise ValueError("One or both audits not found")

        return {
            "audit1": {
                "id": audit1["audit_id"],
                "date": audit1["audit_date"],
                "score": audit1["overall_score"],
                "company": audit1["company_name"]
            },
            "audit2": {
                "id": audit2["audit_id"],
                "date": audit2["audit_date"],
                "score": audit2["overall_score"],
                "company": audit2["company_name"]
            },
            "score_difference": audit2["overall_score"] - audit1["overall_score"],
            "improvement": audit2["overall_score"] > audit1["overall_score"]
        }


async def run_quick_test(question: str, systems: List[AISystemType] = None) -> Dict:
    """
    Run a quick test of a single question across specified AI systems
    Useful for debugging or one-off tests
    """
    if systems is None:
        systems = [AISystemType.CHATGPT, AISystemType.CLAUDE, AISystemType.PERPLEXITY]

    logger.info(f"Running quick test: {question}")
    console.print(f"\n[bold]Testing question:[/bold] {question}\n")

    tester = MultiSystemTester(systems)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Querying AI systems...", total=None)

        results = await tester.test_question(question, runs_per_system=1)

        progress.update(task, completed=True)

    console.print("\n[bold green]Results:[/bold green]\n")

    response_data = {}
    for system, responses in results.items():
        response = responses[0]  # First response
        console.print(f"[cyan]{system.value}:[/cyan]")
        console.print(f"  {response.response_text[:200]}...")
        console.print(f"  Response time: {response.response_time_ms:.0f}ms\n")

        response_data[system.value] = {
            "response": response.response_text,
            "time_ms": response.response_time_ms,
            "metadata": response.metadata
        }

    return response_data
