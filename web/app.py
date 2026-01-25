"""
Flask Web Application for AI Accuracy Audit System
Professional web interface with company-specific databases
"""

import asyncio
import os
import logging
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

logger.info("Starting Flask application initialization...")

from src.core.company_database import CompanyDatabaseManager
from src.core.auditor import AuditEngine
from src.reports.report_generator import ReportGenerator
from src.core.models import (
    CompanyProfile, TestQuestion, AuditConfiguration,
    IndustryType, AISystemType, QuestionPriority
)
from src.config.settings import get_company_output_dir
from src.utils.document_parser import DocumentParser
from src.utils.website_scraper import WebsiteScraper
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Configure file uploads
UPLOAD_FOLDER = Path(__file__).parent.parent / 'data' / 'uploads'
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database manager
logger.info("Initializing database manager...")
try:
    db_manager = CompanyDatabaseManager()
    logger.info("Database manager initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize database manager: {e}", exc_info=True)
    raise


# Simple user model (in production, use proper user database)
class User(UserMixin):
    def __init__(self, id):
        self.id = id


# Demo user (in production, load from database)
DEMO_USERS = {
    'admin': generate_password_hash('admin123')
}


@login_manager.user_loader
def load_user(user_id):
    return User(user_id)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# Routes

@app.route('/')
def index():
    """Landing page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/api/health')
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({'status': 'healthy', 'service': 'ai-accuracy-audit'}), 200


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username in DEMO_USERS and check_password_hash(DEMO_USERS[username], password):
            user = User(username)
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """Logout"""
    logout_user()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard showing all companies"""
    companies = db_manager.list_all_companies()

    # Calculate summary statistics
    total_companies = len(companies)
    total_audits = sum(c['total_audits'] for c in companies)
    avg_score = sum(c['latest_score'] for c in companies if c['latest_score']) / total_companies if total_companies > 0 else 0

    return render_template('dashboard.html',
                         companies=companies,
                         total_companies=total_companies,
                         total_audits=total_audits,
                         avg_score=round(avg_score, 1))


@app.route('/company/<company_name>')
@login_required
def company_detail(company_name):
    """Company detail page with audit history and trends"""
    db = db_manager.get_database(company_name)

    profile = db.get_profile()
    audits = db.get_all_audits()
    trend_data = db.get_audit_trend_data()

    return render_template('company_detail.html',
                         company_name=company_name,
                         profile=profile,
                         audits=audits,
                         trend_data=trend_data)


@app.route('/api/company/<company_name>/trend')
@login_required
def api_company_trend(company_name):
    """API endpoint for trend data"""
    db = db_manager.get_database(company_name)
    trend_data = db.get_audit_trend_data()
    return jsonify(trend_data)


@app.route('/audit/new', methods=['GET', 'POST'])
@login_required
def new_audit():
    """Create new audit - form page"""
    if request.method == 'POST':
        # Store form data in session
        session['audit_config'] = {
            'company_name': request.form.get('company_name'),
            'industry': request.form.get('industry'),
            'website': request.form.get('website'),
            'description': request.form.get('description'),
            'products_services': request.form.getlist('products_services'),
            'value_props': request.form.getlist('value_props'),
            'questions': request.form.getlist('questions'),
            'expected_answers': request.form.getlist('expected_answers'),
            'priorities': request.form.getlist('priorities'),
            'categories': request.form.getlist('categories'),
            'ai_systems': request.form.getlist('ai_systems'),
            'accuracy_threshold': float(request.form.get('accuracy_threshold', 80)),
            'consistency_runs': int(request.form.get('consistency_runs', 3))
        }

        return redirect(url_for('run_audit'))

    # Get existing companies for autofill
    companies = db_manager.list_all_companies()

    # Industry options
    industries = [industry.value for industry in IndustryType]

    # AI systems
    ai_systems = [system.value for system in AISystemType]

    return render_template('new_audit.html',
                         companies=companies,
                         industries=industries,
                         ai_systems=ai_systems)


@app.route('/audit/run', methods=['GET', 'POST'])
@login_required
def run_audit():
    """Execute the audit"""
    if 'audit_config' not in session:
        flash('No audit configuration found. Please start a new audit.', 'error')
        return redirect(url_for('new_audit'))

    config_data = session['audit_config']

    try:
        # Build CompanyProfile
        profile = CompanyProfile(
            company_name=config_data['company_name'],
            industry=IndustryType(config_data['industry']),
            website=config_data.get('website'),
            description=config_data['description'],
            key_products_services=[p for p in config_data['products_services'] if p],
            unique_value_props=[v for v in config_data['value_props'] if v]
        )

        # Build TestQuestions
        test_questions = []
        for i, question in enumerate(config_data['questions']):
            if question and i < len(config_data['expected_answers']):
                priority = QuestionPriority(config_data['priorities'][i]) if i < len(config_data['priorities']) else QuestionPriority.MEDIUM
                category = config_data['categories'][i] if i < len(config_data['categories']) else "General"

                test_questions.append(TestQuestion(
                    question=question,
                    expected_answer=config_data['expected_answers'][i],
                    priority=priority,
                    category=category
                ))

        # Build AI systems list
        ai_systems = [AISystemType[system.upper().replace(" ", "_").replace("(", "").replace(")", "")]
                     for system in config_data['ai_systems']]

        # Create configuration
        config = AuditConfiguration(
            company_profile=profile,
            test_questions=test_questions,
            ai_systems_to_test=ai_systems,
            accuracy_threshold=config_data['accuracy_threshold'],
            consistency_runs=config_data['consistency_runs'],
            include_screenshots=False
        )

        # Run audit (synchronously in web context)
        engine = AuditEngine()
        report = asyncio.run(engine.run_audit(config))

        # Save to company database
        company_db = db_manager.get_database(profile.company_name)
        company_db.save_audit(report)

        # Generate report
        generator = ReportGenerator()
        report_path = generator.generate_report(report)

        # Clear session
        session.pop('audit_config', None)

        flash(f'Audit completed successfully! Overall Score: {report.overall_score:.1f}%', 'success')
        return redirect(url_for('company_detail', company_name=profile.company_name))

    except Exception as e:
        flash(f'Error running audit: {str(e)}', 'error')
        return redirect(url_for('new_audit'))


@app.route('/audit/<audit_id>')
@login_required
def view_audit(audit_id):
    """View specific audit details"""
    # Find which company this audit belongs to
    companies = db_manager.list_all_companies()

    for company in companies:
        db = db_manager.get_database(company['company_name'])
        audit = db.get_audit_by_id(audit_id)

        if audit:
            return render_template('audit_detail.html',
                                 company_name=company['company_name'],
                                 audit=audit)

    flash('Audit not found', 'error')
    return redirect(url_for('dashboard'))


@app.route('/api/company/<company_name>/profile')
@login_required
def api_company_profile(company_name):
    """API endpoint to get company profile for autofill"""
    db = db_manager.get_database(company_name)
    profile = db.get_profile()

    if profile:
        return jsonify({
            'industry': profile.industry.value,
            'website': profile.website,
            'description': profile.description,
            'products_services': profile.key_products_services,
            'value_props': profile.unique_value_props
        })

    return jsonify({'error': 'Company not found'}), 404


@app.route('/api/upload-document', methods=['POST'])
@login_required
def upload_document():
    """Upload and parse company document to extract information"""
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: PDF, DOCX, TXT'}), 400

        # Save file temporarily
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = app.config['UPLOAD_FOLDER'] / unique_filename

        file.save(str(filepath))

        # Parse document and extract information
        parser = DocumentParser()
        extracted_data = parser.parse_document(str(filepath))

        # Clean up temporary file
        filepath.unlink()

        return jsonify({
            'success': True,
            'data': extracted_data
        })

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Error processing document: {str(e)}'}), 500


@app.route('/api/scrape-website', methods=['POST'])
@login_required
def scrape_website():
    """Scrape company website to extract information"""
    try:
        data = request.get_json()
        url = data.get('url')

        if not url:
            return jsonify({'error': 'No URL provided'}), 400

        # Scrape website and extract information
        scraper = WebsiteScraper()
        extracted_data = scraper.scrape_website(url)

        return jsonify({
            'success': True,
            'data': extracted_data
        })

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Error scraping website: {str(e)}'}), 500


logger.info("Flask application initialization complete - ready to serve requests")

if __name__ == '__main__':
    # Development server
    app.run(debug=True, host='0.0.0.0', port=5000)
