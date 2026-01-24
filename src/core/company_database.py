"""
Company-Specific Database Manager
Each company gets its own SQLite database for isolated audit tracking
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
from contextlib import contextmanager

from src.config.settings import DATA_DIR
from src.core.models import (
    AuditReport, CompanyProfile, QuestionResult, Recommendation,
    GapAnalysis, IndustryType
)

logger = logging.getLogger(__name__)


class CompanyDatabase:
    """Manages company-specific SQLite database"""

    def __init__(self, company_name: str):
        self.company_name = company_name

        # Create company databases directory
        self.companies_dir = DATA_DIR / "companies"
        self.companies_dir.mkdir(parents=True, exist_ok=True)

        # Sanitize company name for filename
        safe_name = company_name.replace(" ", "_").replace("/", "_").replace("\\", "_")
        safe_name = "".join(c for c in safe_name if c.isalnum() or c in ('_', '-'))

        self.db_path = self.companies_dir / f"{safe_name}.db"
        self._init_database()

    @contextmanager
    def _get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error for {self.company_name}: {e}")
            raise
        finally:
            conn.close()

    def _init_database(self):
        """Initialize company-specific database schema"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Company profile table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS company_profile (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    company_name TEXT NOT NULL,
                    industry TEXT NOT NULL,
                    website TEXT,
                    description TEXT,
                    key_products_services TEXT,
                    unique_value_props TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Audits table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    audit_id TEXT NOT NULL UNIQUE,
                    audit_date TIMESTAMP NOT NULL,
                    overall_score REAL,
                    total_questions INTEGER,
                    total_responses INTEGER,
                    critical_issues INTEGER DEFAULT 0,
                    moderate_issues INTEGER DEFAULT 0,
                    minor_issues INTEGER DEFAULT 0,
                    system_scores_json TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Test results table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS test_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    audit_id INTEGER NOT NULL,
                    question TEXT NOT NULL,
                    expected_answer TEXT NOT NULL,
                    priority TEXT,
                    category TEXT,
                    weighted_average_score REAL,
                    consistency_score REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (audit_id) REFERENCES audits (id)
                )
            """)

            # AI responses table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ai_responses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_result_id INTEGER NOT NULL,
                    system_name TEXT NOT NULL,
                    response_text TEXT NOT NULL,
                    response_time_ms REAL,
                    score REAL,
                    factual_errors TEXT,
                    missing_info TEXT,
                    outdated_info TEXT,
                    assessment TEXT,
                    metadata_json TEXT,
                    timestamp TIMESTAMP,
                    FOREIGN KEY (test_result_id) REFERENCES test_results (id)
                )
            """)

            # Recommendations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    audit_id INTEGER NOT NULL,
                    recommendation TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    category TEXT,
                    effort TEXT,
                    timeline TEXT,
                    impact TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (audit_id) REFERENCES audits (id)
                )
            """)

            # Gap analysis table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS gap_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    audit_id INTEGER NOT NULL,
                    common_themes TEXT,
                    root_causes TEXT,
                    quick_wins TEXT,
                    strategic_gaps TEXT,
                    FOREIGN KEY (audit_id) REFERENCES audits (id)
                )
            """)

            conn.commit()
            logger.info(f"Database initialized for {self.company_name}")

    def save_profile(self, profile: CompanyProfile):
        """Save or update company profile"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM company_profile WHERE id = 1")
            existing = cursor.fetchone()

            if existing:
                cursor.execute("""
                    UPDATE company_profile SET
                        company_name = ?,
                        industry = ?,
                        website = ?,
                        description = ?,
                        key_products_services = ?,
                        unique_value_props = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = 1
                """, (
                    profile.company_name,
                    profile.industry.value,
                    profile.website,
                    profile.description,
                    json.dumps(profile.key_products_services),
                    json.dumps(profile.unique_value_props)
                ))
            else:
                cursor.execute("""
                    INSERT INTO company_profile (
                        id, company_name, industry, website, description,
                        key_products_services, unique_value_props
                    ) VALUES (1, ?, ?, ?, ?, ?, ?)
                """, (
                    profile.company_name,
                    profile.industry.value,
                    profile.website,
                    profile.description,
                    json.dumps(profile.key_products_services),
                    json.dumps(profile.unique_value_props)
                ))

    def get_profile(self) -> Optional[CompanyProfile]:
        """Get company profile"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM company_profile WHERE id = 1")
            row = cursor.fetchone()

            if row:
                return CompanyProfile(
                    company_name=row['company_name'],
                    industry=IndustryType(row['industry']),
                    website=row['website'],
                    description=row['description'],
                    key_products_services=json.loads(row['key_products_services']) if row['key_products_services'] else [],
                    unique_value_props=json.loads(row['unique_value_props']) if row['unique_value_props'] else []
                )
            return None

    def save_audit(self, report: AuditReport) -> int:
        """Save complete audit report"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Save/update profile
            self.save_profile(report.company_profile)

            # Insert audit record
            cursor.execute("""
                INSERT INTO audits (
                    audit_id, audit_date, overall_score,
                    total_questions, total_responses,
                    critical_issues, moderate_issues, minor_issues,
                    system_scores_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                report.audit_id,
                report.audit_date,
                report.overall_score,
                report.total_questions_tested,
                report.total_responses_collected,
                report.critical_issues_count,
                report.moderate_issues_count,
                report.minor_issues_count,
                json.dumps(report.system_scores)
            ))

            audit_db_id = cursor.lastrowid

            # Save question results and responses
            for qr in report.question_results:
                cursor.execute("""
                    INSERT INTO test_results (
                        audit_id, question, expected_answer, priority, category,
                        weighted_average_score, consistency_score
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    audit_db_id,
                    qr.question,
                    qr.expected_answer,
                    qr.priority.value,
                    qr.category,
                    qr.weighted_average_score,
                    qr.consistency_score
                ))

                test_result_id = cursor.lastrowid

                # Save AI responses
                for response in qr.responses:
                    system_score = qr.scores.get(response.system.value)

                    cursor.execute("""
                        INSERT INTO ai_responses (
                            test_result_id, system_name, response_text,
                            response_time_ms, score, factual_errors, missing_info,
                            outdated_info, assessment, metadata_json, timestamp
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        test_result_id,
                        response.system.value,
                        response.response_text,
                        response.response_time_ms,
                        system_score.score if system_score else None,
                        json.dumps(system_score.factual_errors) if system_score else None,
                        json.dumps(system_score.missing_info) if system_score else None,
                        json.dumps(system_score.outdated_info) if system_score else None,
                        system_score.assessment if system_score else None,
                        json.dumps(response.metadata),
                        response.timestamp
                    ))

            # Save recommendations
            for rec in report.recommendations:
                cursor.execute("""
                    INSERT INTO recommendations (
                        audit_id, recommendation, priority, category,
                        effort, timeline, impact
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    audit_db_id,
                    rec.recommendation,
                    rec.priority,
                    rec.category,
                    rec.effort,
                    rec.timeline,
                    rec.impact
                ))

            # Save gap analysis
            if report.gap_analysis:
                cursor.execute("""
                    INSERT INTO gap_analysis (
                        audit_id, common_themes, root_causes,
                        quick_wins, strategic_gaps
                    ) VALUES (?, ?, ?, ?, ?)
                """, (
                    audit_db_id,
                    json.dumps(report.gap_analysis.common_themes),
                    json.dumps(report.gap_analysis.root_causes),
                    json.dumps(report.gap_analysis.quick_wins),
                    json.dumps(report.gap_analysis.strategic_gaps)
                ))

            logger.info(f"Saved audit {report.audit_id} for {self.company_name}")
            return audit_db_id

    def get_all_audits(self) -> List[Dict[str, Any]]:
        """Get all audits for this company"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM audits
                ORDER BY audit_date DESC
            """)
            return [dict(row) for row in cursor.fetchall()]

    def get_audit_trend_data(self) -> List[Dict[str, Any]]:
        """Get data for trend visualization"""
        audits = self.get_all_audits()

        trend_data = []
        for audit in reversed(audits):  # Chronological order
            trend_data.append({
                'date': audit['audit_date'][:10] if audit['audit_date'] else '',
                'score': audit['overall_score'],
                'critical_issues': audit['critical_issues'],
                'moderate_issues': audit['moderate_issues'],
                'minor_issues': audit['minor_issues']
            })

        return trend_data

    def get_latest_audit(self) -> Optional[Dict[str, Any]]:
        """Get most recent audit"""
        audits = self.get_all_audits()
        return audits[0] if audits else None

    def get_audit_by_id(self, audit_id: str) -> Optional[Dict[str, Any]]:
        """Get specific audit by ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM audits WHERE audit_id = ?", (audit_id,))
            row = cursor.fetchone()
            return dict(row) if row else None


class CompanyDatabaseManager:
    """Manages all company databases"""

    def __init__(self):
        self.companies_dir = DATA_DIR / "companies"
        self.companies_dir.mkdir(parents=True, exist_ok=True)

    def get_database(self, company_name: str) -> CompanyDatabase:
        """Get or create database for a company"""
        return CompanyDatabase(company_name)

    def list_all_companies(self) -> List[Dict[str, Any]]:
        """List all companies with their latest audit info"""
        companies = []

        for db_file in self.companies_dir.glob("*.db"):
            # Extract company name from filename
            company_name = db_file.stem.replace("_", " ")

            try:
                db = CompanyDatabase(company_name)
                profile = db.get_profile()
                latest_audit = db.get_latest_audit()
                all_audits = db.get_all_audits()

                companies.append({
                    'company_name': profile.company_name if profile else company_name,
                    'industry': profile.industry.value if profile else 'Unknown',
                    'website': profile.website if profile else None,
                    'total_audits': len(all_audits),
                    'latest_audit_date': latest_audit['audit_date'][:10] if latest_audit else None,
                    'latest_score': latest_audit['overall_score'] if latest_audit else None,
                    'db_path': str(db_file)
                })
            except Exception as e:
                logger.error(f"Error loading company {company_name}: {e}")
                continue

        # Sort by company name
        companies.sort(key=lambda x: x['company_name'])

        return companies
