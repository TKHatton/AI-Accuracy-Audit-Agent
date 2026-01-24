"""
Professional Report Generator
Creates high-quality DOCX and PDF reports for AI Accuracy Audits
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from src.core.models import AuditReport, QuestionResult, Recommendation
from src.config.settings import SCORE_CATEGORIES, REPORT_BRANDING, get_company_output_dir

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates professional audit reports using python-docx"""

    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir  # Can be None, will be determined per report

    def _set_cell_background(self, cell, color_hex: str):
        """Set background color for a table cell"""
        shading_elm = OxmlElement('w:shd')
        shading_elm.set(qn('w:fill'), color_hex)
        cell._element.get_or_add_tcPr().append(shading_elm)

    def _get_score_category(self, score: float) -> dict:
        """Get category info for a score"""
        for category, info in SCORE_CATEGORIES.items():
            min_score, max_score = info["range"]
            if min_score <= score <= max_score:
                return info
        return SCORE_CATEGORIES["moderate_concern"]

    def _add_styled_heading(self, doc: Document, text: str, level: int):
        """Add a styled heading"""
        heading = doc.add_heading(text, level=level)
        heading.style = f'Heading {level}'
        return heading

    def _add_score_box(self, doc: Document, score: float, label: str):
        """Add a colored score display box"""
        score_cat = self._get_score_category(score)

        # Create table for score box
        table = doc.add_table(rows=1, cols=1)
        table.alignment = WD_ALIGN_PARAGRAPH.CENTER

        cell = table.rows[0].cells[0]
        self._set_cell_background(cell, score_cat['color'])

        # Add score text
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        run = paragraph.add_run("Overall Accuracy Score\n")
        run.font.size = Pt(14)
        run.font.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)

        run = paragraph.add_run(f"{score:.1f}%\n")
        run.font.size = Pt(28)
        run.font.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)

        run = paragraph.add_run(label)
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(255, 255, 255)

    def generate_report(self, audit_report: AuditReport) -> Path:
        """Generate complete audit report as DOCX file"""
        logger.info(f"Generating report for audit: {audit_report.audit_id}")

        # Get company-specific output directory
        output_dir = get_company_output_dir(
            audit_report.company_profile.company_name,
            audit_report.audit_date
        )

        # Create document
        doc = Document()

        # Set document properties
        doc.core_properties.title = f"AI Accuracy Audit - {audit_report.company_profile.company_name}"
        doc.core_properties.author = "AI Accuracy Audit System"
        doc.core_properties.created = audit_report.audit_date

        # Configure styles
        self._configure_styles(doc)

        # Title page
        self._add_title_page(doc, audit_report)
        doc.add_page_break()

        # Executive summary
        self._add_executive_summary(doc, audit_report)
        doc.add_page_break()

        # Detailed findings
        self._add_detailed_findings(doc, audit_report)
        doc.add_page_break()

        # Gap analysis
        if audit_report.gap_analysis:
            self._add_gap_analysis(doc, audit_report)
            doc.add_page_break()

        # System comparison
        if audit_report.system_scores:
            self._add_system_comparison(doc, audit_report)
            doc.add_page_break()

        # Recommendations
        if audit_report.recommendations:
            self._add_recommendations(doc, audit_report)
            doc.add_page_break()

        # Footer
        self._add_footer(doc, audit_report)

        # Save document with simple filename
        filename = "AI_Accuracy_Audit_Report.docx"
        output_path = output_dir / filename

        doc.save(output_path)
        logger.info(f"Report generated: {output_path}")

        return output_path

    def _configure_styles(self, doc: Document):
        """Configure document styles"""
        styles = doc.styles

        # Modify heading styles
        for i in range(1, 4):
            style = styles[f'Heading {i}']
            style.font.name = 'Arial'
            style.font.color.rgb = RGBColor(0, 123, 255)  # Blue color

    def _add_title_page(self, doc: Document, report: AuditReport):
        """Add title page"""
        # Title
        title = doc.add_heading("AI ACCURACY AUDIT REPORT", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in title.runs:
            run.font.size = Pt(24)
            run.font.color.rgb = RGBColor(0, 123, 255)

        # Company name
        company = doc.add_heading(report.company_profile.company_name, 1)
        company.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Date
        date_para = doc.add_paragraph(report.audit_date.strftime("%B %d, %Y"))
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        date_para.runs[0].font.size = Pt(12)
        date_para.runs[0].font.color.rgb = RGBColor(128, 128, 128)

        doc.add_paragraph()  # Spacer

        # Overall score box
        if report.overall_score:
            score_cat = self._get_score_category(report.overall_score)
            self._add_score_box(doc, report.overall_score, score_cat['label'])

    def _add_executive_summary(self, doc: Document, report: AuditReport):
        """Add executive summary"""
        self._add_styled_heading(doc, "Executive Summary", 1)

        company = report.company_profile
        score = report.overall_score or 0

        # Build summary
        summary_text = f"This audit evaluated how {len(report.system_scores)} AI systems understand {company.company_name}'s business across {report.total_questions_tested} key questions. "

        if score >= 80:
            summary_text += f"The overall accuracy score of {score:.1f}% indicates that AI systems generally have accurate information about {company.company_name}. "
        elif score >= 60:
            summary_text += f"The overall accuracy score of {score:.1f}% indicates moderate accuracy with room for improvement. "
        else:
            summary_text += f"The overall accuracy score of {score:.1f}% indicates significant gaps in AI knowledge that require immediate attention. "

        if report.previous_audit_score and report.score_improvement:
            if report.score_improvement > 0:
                summary_text += f"This represents a {abs(report.score_improvement):.1f}% improvement from the previous audit. "
            elif report.score_improvement < 0:
                summary_text += f"This represents a {abs(report.score_improvement):.1f}% decline from the previous audit. "

        total_issues = report.critical_issues_count + report.moderate_issues_count + report.minor_issues_count
        summary_text += f"\n\nThe audit identified {total_issues} issues requiring attention: {report.critical_issues_count} critical, {report.moderate_issues_count} moderate, and {report.minor_issues_count} minor."

        doc.add_paragraph(summary_text)

        # Key metrics table
        doc.add_paragraph()
        self._add_styled_heading(doc, "Key Metrics", 2)

        table = doc.add_table(rows=5, cols=2)
        table.style = 'Light Grid Accent 1'

        metrics = [
            ("Overall Accuracy Score", f"{score:.1f}%"),
            ("Total Questions Tested", str(report.total_questions_tested)),
            ("AI Systems Evaluated", str(len(report.system_scores))),
            ("Total Responses Collected", str(report.total_responses_collected)),
            ("Critical Issues", str(report.critical_issues_count))
        ]

        for i, (label, value) in enumerate(metrics):
            table.rows[i].cells[0].text = label
            table.rows[i].cells[1].text = value
            table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True

    def _add_detailed_findings(self, doc: Document, report: AuditReport):
        """Add detailed findings section"""
        self._add_styled_heading(doc, "Detailed Findings", 1)

        doc.add_paragraph("This section provides detailed analysis of questions with the most significant accuracy concerns.")

        # Sort by score (lowest first)
        sorted_results = sorted(
            report.question_results,
            key=lambda r: r.weighted_average_score or 0
        )

        # Show top 15 lowest scoring questions
        for i, qr in enumerate(sorted_results[:15], 1):
            score = qr.weighted_average_score or 0
            score_cat = self._get_score_category(score)

            # Question heading
            self._add_styled_heading(doc, f"Q{i}: {qr.question}", 3)

            # Score
            score_para = doc.add_paragraph()
            run = score_para.add_run(f"Score: {score:.1f}% - {score_cat['label']}")
            run.font.bold = True
            run.font.color.rgb = RGBColor(
                int(score_cat['color'][0:2], 16),
                int(score_cat['color'][2:4], 16),
                int(score_cat['color'][4:6], 16)
            )

            # Expected answer
            doc.add_paragraph(f"Expected Answer: {qr.expected_answer}")

            # Issues
            if qr.issues_summary:
                doc.add_paragraph("Issues Identified:", style='Heading 4')
                for issue in qr.issues_summary[:5]:
                    doc.add_paragraph(issue, style='List Bullet')

            doc.add_paragraph()  # Spacer

    def _add_gap_analysis(self, doc: Document, report: AuditReport):
        """Add gap analysis section"""
        self._add_styled_heading(doc, "Gap Analysis", 1)

        gap = report.gap_analysis

        sections = [
            ("Common Themes", gap.common_themes),
            ("Root Causes", gap.root_causes),
            ("Quick Wins", gap.quick_wins),
            ("Strategic Gaps", gap.strategic_gaps)
        ]

        for title, items in sections:
            if items:
                self._add_styled_heading(doc, title, 2)
                for item in items:
                    doc.add_paragraph(item, style='List Bullet')
                doc.add_paragraph()  # Spacer

    def _add_system_comparison(self, doc: Document, report: AuditReport):
        """Add system comparison section"""
        self._add_styled_heading(doc, "AI System Comparison", 1)

        doc.add_paragraph("Performance comparison across tested AI systems:")

        # Sort systems by score
        sorted_systems = sorted(report.system_scores.items(), key=lambda x: x[1], reverse=True)

        # Create table
        table = doc.add_table(rows=len(sorted_systems) + 1, cols=3)
        table.style = 'Light Grid Accent 1'

        # Header row
        header_cells = table.rows[0].cells
        header_cells[0].text = "AI System"
        header_cells[1].text = "Average Score"
        header_cells[2].text = "Rating"

        for cell in header_cells:
            cell.paragraphs[0].runs[0].font.bold = True

        # Data rows
        for i, (system, score) in enumerate(sorted_systems, 1):
            score_cat = self._get_score_category(score)

            table.rows[i].cells[0].text = system
            table.rows[i].cells[1].text = f"{score:.1f}%"
            table.rows[i].cells[2].text = score_cat['label']

    def _add_recommendations(self, doc: Document, report: AuditReport):
        """Add recommendations section"""
        self._add_styled_heading(doc, "Priority Recommendations", 1)

        doc.add_paragraph("Based on the audit findings, here are actionable recommendations:")

        for i, rec in enumerate(report.recommendations[:10], 1):
            # Recommendation heading
            self._add_styled_heading(doc, f"{i}. {rec.recommendation[:80]}...", 3)

            # Details
            details_para = doc.add_paragraph()
            details_para.add_run("Priority: ").font.bold = True
            details_para.add_run(f"{rec.priority}  |  ")
            details_para.add_run("Effort: ").font.bold = True
            details_para.add_run(f"{rec.effort}  |  ")
            details_para.add_run("Timeline: ").font.bold = True
            details_para.add_run(rec.timeline)

            # Impact
            impact_para = doc.add_paragraph()
            impact_para.add_run("Expected Impact: ").font.bold = True
            impact_para.add_run(rec.impact)

            doc.add_paragraph()  # Spacer

    def _add_footer(self, doc: Document, report: AuditReport):
        """Add footer information"""
        footer_para = doc.add_paragraph()
        footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        run = footer_para.add_run(f"Report generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}\n")
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(153, 153, 153)
        run.font.italic = True

        run = footer_para.add_run(f"Audit ID: {report.audit_id}")
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(153, 153, 153)
        run.font.italic = True
