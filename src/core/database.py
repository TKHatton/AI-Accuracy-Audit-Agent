"""
Database operations for AI Accuracy Audit System
SQLite database for storing audit history and client information
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
from contextlib import contextmanager

from src.config.settings import DATABASE_PATH
from src.core.models import (
    AuditReport, CompanyProfile, QuestionResult, Recommendation,
    GapAnalysis, TestQuestion, AIResponse, AccuracyScore
)

logger = logging.getLogger(__name__)


class AuditDatabase:
    """Manages SQLite database for audit storage and retrieval"""

    def __init__(self, db_path: Path = DATABASE_PATH):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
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
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()

    def _init_database(self):
        """Initialize database schema"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Clients table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company_name TEXT NOT NULL UNIQUE,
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
                    client_id INTEGER NOT NULL,
                    audit_date TIMESTAMP NOT NULL,
                    overall_score REAL,
                    total_questions INTEGER,
                    total_responses INTEGER,
                    critical_issues INTEGER DEFAULT 0,
                    moderate_issues INTEGER DEFAULT 0,
                    minor_issues INTEGER DEFAULT 0,
                    config_json TEXT,
                    system_scores_json TEXT,
                    previous_audit_score REAL,
                    score_improvement REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (client_id) REFERENCES clients (id)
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
            logger.info("Database initialized successfully")

    def save_client(self, profile: CompanyProfile) -> int:
        """Save or update client profile, return client ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Check if client exists
            cursor.execute(
                "SELECT id FROM clients WHERE company_name = ?",
                (profile.company_name,)
            )
            existing = cursor.fetchone()

            if existing:
                # Update existing client
                client_id = existing[0]
                cursor.execute("""
                    UPDATE clients SET
                        industry = ?,
                        website = ?,
                        description = ?,
                        key_products_services = ?,
                        unique_value_props = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (
                    profile.industry.value,
                    profile.website,
                    profile.description,
                    json.dumps(profile.key_products_services),
                    json.dumps(profile.unique_value_props),
                    client_id
                ))
                logger.info(f"Updated client profile: {profile.company_name}")
            else:
                # Insert new client
                cursor.execute("""
                    INSERT INTO clients (
                        company_name, industry, website, description,
                        key_products_services, unique_value_props
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    profile.company_name,
                    profile.industry.value,
                    profile.website,
                    profile.description,
                    json.dumps(profile.key_products_services),
                    json.dumps(profile.unique_value_props)
                ))
                client_id = cursor.lastrowid
                logger.info(f"Created new client: {profile.company_name}")

            return client_id

    def save_audit(self, report: AuditReport) -> int:
        """Save complete audit report, return audit database ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Save client profile
            client_id = self.save_client(report.company_profile)

            # Insert audit record
            cursor.execute("""
                INSERT INTO audits (
                    audit_id, client_id, audit_date, overall_score,
                    total_questions, total_responses,
                    critical_issues, moderate_issues, minor_issues,
                    system_scores_json, previous_audit_score, score_improvement
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                report.audit_id,
                client_id,
                report.audit_date,
                report.overall_score,
                report.total_questions_tested,
                report.total_responses_collected,
                report.critical_issues_count,
                report.moderate_issues_count,
                report.minor_issues_count,
                json.dumps(report.system_scores),
                report.previous_audit_score,
                report.score_improvement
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

                # Save AI responses for this question
                for response in qr.responses:
                    # Get score for this system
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

            logger.info(f"Saved audit: {report.audit_id}")
            return audit_db_id

    def get_client_audits(self, company_name: str) -> List[Dict[str, Any]]:
        """Get all audits for a client"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT a.* FROM audits a
                JOIN clients c ON a.client_id = c.id
                WHERE c.company_name = ?
                ORDER BY a.audit_date DESC
            """, (company_name,))

            audits = []
            for row in cursor.fetchall():
                audits.append(dict(row))

            return audits

    def get_previous_audit_score(self, company_name: str) -> Optional[float]:
        """Get the most recent audit score for a client"""
        audits = self.get_client_audits(company_name)
        if audits:
            return audits[0].get('overall_score')
        return None

    def get_audit_by_id(self, audit_id: str) -> Optional[Dict[str, Any]]:
        """Get audit by audit_id"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT a.*, c.company_name, c.industry
                FROM audits a
                JOIN clients c ON a.client_id = c.id
                WHERE a.audit_id = ?
            """, (audit_id,))

            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

    def list_clients(self) -> List[Dict[str, Any]]:
        """List all clients"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT c.*,
                       COUNT(a.id) as audit_count,
                       MAX(a.audit_date) as last_audit_date,
                       MAX(a.overall_score) as last_score
                FROM clients c
                LEFT JOIN audits a ON c.id = a.client_id
                GROUP BY c.id
                ORDER BY c.company_name
            """)

            clients = []
            for row in cursor.fetchall():
                clients.append(dict(row))

            return clients

    def get_audit_stats(self) -> Dict[str, Any]:
        """Get overall audit statistics"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Total audits
            cursor.execute("SELECT COUNT(*) as total FROM audits")
            total_audits = cursor.fetchone()['total']

            # Total clients
            cursor.execute("SELECT COUNT(*) as total FROM clients")
            total_clients = cursor.fetchone()['total']

            # Average score
            cursor.execute("SELECT AVG(overall_score) as avg_score FROM audits")
            avg_score = cursor.fetchone()['avg_score'] or 0

            # Recent audits
            cursor.execute("""
                SELECT COUNT(*) as recent
                FROM audits
                WHERE audit_date >= datetime('now', '-30 days')
            """)
            recent_audits = cursor.fetchone()['recent']

            return {
                "total_audits": total_audits,
                "total_clients": total_clients,
                "average_score": round(avg_score, 2),
                "recent_audits_30_days": recent_audits
            }

    def delete_audit(self, audit_id: str) -> bool:
        """Delete an audit and all related data"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Get audit database ID
            cursor.execute("SELECT id FROM audits WHERE audit_id = ?", (audit_id,))
            row = cursor.fetchone()

            if not row:
                logger.warning(f"Audit not found: {audit_id}")
                return False

            audit_db_id = row['id']

            # Delete in reverse order of dependencies
            cursor.execute("DELETE FROM gap_analysis WHERE audit_id = ?", (audit_db_id,))
            cursor.execute("DELETE FROM recommendations WHERE audit_id = ?", (audit_db_id,))

            # Delete AI responses
            cursor.execute("""
                DELETE FROM ai_responses
                WHERE test_result_id IN (
                    SELECT id FROM test_results WHERE audit_id = ?
                )
            """, (audit_db_id,))

            cursor.execute("DELETE FROM test_results WHERE audit_id = ?", (audit_db_id,))
            cursor.execute("DELETE FROM audits WHERE id = ?", (audit_db_id,))

            logger.info(f"Deleted audit: {audit_id}")
            return True
