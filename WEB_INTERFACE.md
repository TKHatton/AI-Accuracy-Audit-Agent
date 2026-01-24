# Web Interface Guide

Professional web-based interface for the AI Accuracy Audit System. Run audits through your browser with beautiful dashboards and trend visualization!

## Features

✨ **Beautiful Web Interface** - Professional Bootstrap-based UI
📊 **Trend Visualization** - Interactive charts with Chart.js
🗄️ **Company-Specific Databases** - Each company gets its own SQLite database
📈 **Quarterly Tracking** - Visualize score improvements over time
🔐 **Secure Login** - Flask-Login authentication
📱 **Responsive Design** - Works on desktop, tablet, and mobile

## Quick Start

### 1. Install Dependencies

```bash
# Make sure you're in the project root
cd AI-Accuracy-Audit-Agent

# Activate virtual environment
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Mac/Linux

# Install all dependencies (includes Flask)
pip install -r requirements.txt
```

### 2. Start the Web Server

```bash
# Option 1: From web directory
cd web
python app.py

# Option 2: Direct Python
python web/app.py

# Option 3: Using Flask command
cd web
flask --app app run
```

### 3. Access the Interface

Open your browser and navigate to:
```
http://localhost:5000
```

### 4. Login

**Demo Credentials:**
- Username: `admin`
- Password: `admin123`

## Interface Overview

### 📊 Dashboard
**URL:** `http://localhost:5000/dashboard`

**Features:**
- Summary statistics (total companies, audits, average score)
- Company cards with latest scores
- Quick access to all companies
- "New Audit" button

**What You See:**
```
┌─────────────────────────────────────────────┐
│  Dashboard                                  │
├─────────────────────────────────────────────┤
│                                             │
│  [12 Companies] [48 Audits] [78.5% Avg]    │
│                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ Acme Inc │  │ Beta Corp│  │ Tech Ltd │ │
│  │ SaaS     │  │ Retail   │  │ Finance  │ │
│  │ 3 audits │  │ 2 audits │  │ 4 audits │ │
│  │ 78.5%    │  │ 85.2%    │  │ 72.3%    │ │
│  └──────────┘  └──────────┘  └──────────┘ │
└─────────────────────────────────────────────┘
```

### 🏢 Company Detail
**URL:** `http://localhost:5000/company/<company_name>`

**Features:**
- Company profile information
- Interactive trend charts (Score & Issues over time)
- Complete audit history table
- Quick access to reports

**Trend Charts:**
- **Accuracy Trend** - Line chart showing score progression
- **Issues Trend** - Stacked bar chart showing critical/moderate/minor issues

**Example:**
```
┌─────────────────────────────────────────────┐
│  Acme Software                              │
├─────────────────────────────────────────────┤
│  Profile: SaaS / Software                   │
│  Website: acme.com                          │
│                                             │
│  📈 Accuracy Trend                          │
│  [Interactive Line Chart]                   │
│  Q1: 72.3%  Q2: 78.5%  Q3: 85.2% ↑         │
│                                             │
│  Audit History:                             │
│  2024-01-15  72.3%  [View]                 │
│  2024-04-15  78.5%  [View]                 │
│  2024-07-15  85.2%  [View]                 │
└─────────────────────────────────────────────┘
```

### ➕ New Audit Form
**URL:** `http://localhost:5000/audit/new`

**4-Step Process:**

#### Step 1: Company Information
- Company name (autocomplete for existing)
- Industry selection
- Website URL
- Description
- Products/Services (dynamic fields)
- Key differentiators

**Auto-fill Feature:** Type an existing company name and the form automatically fills with saved data!

#### Step 2: Test Questions
- Add multiple questions
- Provide expected answers
- Set priority (Critical, High, Medium, Low)
- Categorize questions
- Dynamic add/remove

#### Step 3: AI Systems
Checkboxes for:
- ChatGPT
- Claude
- Perplexity
- Gemini
- Bing Copilot
- You.com

#### Step 4: Settings
- Minimum acceptable score (0-100)
- Consistency runs per question (1-5)

### 🔍 Audit Detail
**URL:** `http://localhost:5000/audit/<audit_id>`

**Shows:**
- Overall score (large, color-coded badge)
- Key metrics (questions, responses, issues)
- Audit ID
- AI system performance breakdown
- Link to full DOCX report

## Company-Specific Databases

### Database Structure

Each company gets its own isolated database:

```
data/
└── companies/
    ├── Acme_Software.db
    ├── Beta_Corporation.db
    └── Tech_Startup_Inc.db
```

### Benefits

✅ **Data Isolation** - Each company's data is completely separate
✅ **Easy Backup** - Backup individual company databases
✅ **Privacy** - No cross-company data leakage
✅ **Scalability** - Add unlimited companies without database bloat
✅ **Portability** - Send client their database file

### Database Contents

Each company database contains:
- **Company Profile** - Industry, website, description, etc.
- **Audits** - All audit records for this company
- **Test Results** - Question-level results
- **AI Responses** - Full responses from each AI system
- **Recommendations** - Generated recommendations
- **Gap Analysis** - Identified gaps and themes

### Accessing Company Data

**Via Web Interface:**
- Navigate to company detail page
- View all audits and trends

**Via API:**
```python
from src.core.company_database import CompanyDatabaseManager

manager = CompanyDatabaseManager()

# Get database for specific company
db = manager.get_database("Acme Software")

# Get all audits
audits = db.get_all_audits()

# Get trend data for charts
trends = db.get_audit_trend_data()

# Get company profile
profile = db.get_profile()
```

## Trend Visualization

### Score Trend Chart

**Chart Type:** Line Chart
**Shows:** Accuracy score over time
**X-Axis:** Audit dates
**Y-Axis:** Score percentage (0-100%)

**Features:**
- Smooth curve with tension
- Fill under line
- Interactive tooltips
- Hover for details

### Issues Trend Chart

**Chart Type:** Stacked Bar Chart
**Shows:** Issues breakdown over time
**Colors:**
- Red: Critical issues
- Yellow: Moderate issues
- Blue: Minor issues

**Features:**
- Stacked to show total issues
- Interactive tooltips
- Hover for breakdown

## Running the Web App

### Development Mode

```bash
cd web
python app.py

# Server starts on http://localhost:5000
# Debug mode enabled
# Auto-reload on code changes
```

### Production Mode

```bash
# Set production secret key
export SECRET_KEY="your-secret-key-here"

# Run with gunicorn (install separately)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Or with waitress (Windows-friendly)
pip install waitress
waitress-serve --port=5000 app:app
```

### Configuration

**Environment Variables:**
```bash
# Required
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...

# Optional
SECRET_KEY=your-secret-key-for-flask
FLASK_ENV=development  # or production
```

**Security Notes:**
- Change `SECRET_KEY` in production
- Use proper user authentication (not demo users)
- Enable HTTPS in production
- Add rate limiting
- Configure CORS if needed

## User Authentication

### Current Implementation

**Demo mode** with hardcoded credentials:
- Username: `admin`
- Password: `admin123` (hashed)

### Production Setup

Replace demo users with proper user database:

```python
# In web/app.py, replace DEMO_USERS with database-backed users

from flask_sqlalchemy import SQLAlchemy

# Add user table
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True)
    password_hash = db.Column(db.String(120))
    email = db.Column(db.String(120))

# Implement proper user management
```

### Adding Users

**For production, implement:**
- User registration endpoint
- Password reset
- Email verification
- Role-based access control (admin, viewer, etc.)
- Multi-factor authentication (optional)

## API Endpoints

### Company Profile API
```
GET /api/company/<company_name>/profile
```
Returns company profile for autofill.

**Response:**
```json
{
  "industry": "SaaS / Software",
  "website": "https://acme.com",
  "description": "...",
  "products_services": [...],
  "value_props": [...]
}
```

### Trend Data API
```
GET /api/company/<company_name>/trend
```
Returns trend data for charts.

**Response:**
```json
[
  {
    "date": "2024-01-15",
    "score": 72.3,
    "critical_issues": 5,
    "moderate_issues": 8,
    "minor_issues": 3
  },
  {
    "date": "2024-04-15",
    "score": 78.5,
    "critical_issues": 3,
    "moderate_issues": 6,
    "minor_issues": 2
  }
]
```

## Customization

### Branding

**Colors:** Edit `web/templates/base.html`:
```css
:root {
    --primary-color: #007BFF;  /* Your brand color */
    --success-color: #28A745;
    --warning-color: #FFC107;
    --danger-color: #DC3545;
}
```

### Logo

Add your logo:
```html
<!-- In base.html navbar -->
<a class="navbar-brand" href="{{ url_for('dashboard') }}">
    <img src="{{ url_for('static', filename='logo.png') }}" height="30">
    <strong>Your Company Name</strong>
</a>
```

### Email Notifications

Add email alerts when audit completes:

```python
# In web/app.py after audit completion
from flask_mail import Mail, Message

mail = Mail(app)

# Send notification
msg = Message('Audit Complete',
              sender='noreply@yourcompany.com',
              recipients=['client@example.com'])
msg.body = f'Your audit is complete! Score: {report.overall_score:.1f}%'
mail.send(msg)
```

## Troubleshooting

### Port Already in Use
```bash
# Windows: Find and kill process on port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill
```

### Can't Access from Other Devices
```bash
# Change host to 0.0.0.0
python app.py  # Already configured
# Then access via http://<your-ip>:5000
```

### Charts Not Loading
- Check JavaScript console for errors
- Ensure Chart.js CDN is accessible
- Verify trend data is being returned

### Database Errors
- Check `data/companies/` directory exists
- Verify write permissions
- Check database file isn't locked

### Form Submission Errors
- Check all required fields filled
- Verify at least one question added
- Ensure at least one AI system selected

## Comparison: CLI vs Web Interface

| Feature | CLI | Web Interface |
|---------|-----|---------------|
| **Setup** | Terminal commands | Browser-based |
| **Input** | Interactive prompts | Web forms |
| **Output** | DOCX reports | DOCX + Dashboard |
| **Trends** | Manual comparison | Auto charts |
| **Multi-user** | Sequential | Concurrent |
| **Remote Access** | SSH required | URL accessible |
| **Mobile** | No | Yes |
| **Best For** | Power users | Teams, clients |

**Use CLI when:**
- Running on server
- Automation/scripting
- No GUI available

**Use Web when:**
- Team collaboration
- Client demonstrations
- Visual trend analysis
- Remote access needed

## Benefits of Web Interface

### For You (Service Provider)
✅ **Professional presentation** to clients
✅ **Easy demos** - just share URL
✅ **Historical tracking** - clients see progress
✅ **Less training** - intuitive web forms
✅ **Remote work** - access from anywhere

### For Your Clients
✅ **Self-service** - view their own data anytime
✅ **Visual trends** - see improvements clearly
✅ **Easy access** - no software to install
✅ **Mobile friendly** - check on phone/tablet
✅ **Shareable** - show reports to stakeholders

## Next Steps

1. **Start the server:** `python web/app.py`
2. **Login:** Use demo credentials
3. **Create first audit:** Click "New Audit"
4. **View trends:** After 2+ audits for same company
5. **Customize:** Update branding, add users

## Advanced Features (Future)

Potential enhancements:
- [ ] Export trend data to CSV/Excel
- [ ] Email report delivery
- [ ] Scheduled recurring audits
- [ ] Multi-user with permissions
- [ ] Client portal (clients login to see their data)
- [ ] PDF generation from web interface
- [ ] Webhook notifications
- [ ] API key management
- [ ] Bulk audit uploads

---

**Ready to use?** Run `python web/app.py` and open http://localhost:5000
