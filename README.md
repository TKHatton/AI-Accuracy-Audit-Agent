# AI Accuracy Audit Agent

A production-grade Python CLI tool that conducts comprehensive AI accuracy audits for businesses. This is a premium service ($750-$1,500/audit) that helps companies understand how AI systems represent their brand and identify accuracy gaps.

## Features

### Core Capabilities
- **Multi-AI Testing**: Test questions across ChatGPT, Claude, Perplexity, Gemini, and more
- **Smart Scoring**: Combines semantic similarity with AI-powered factual analysis
- **Professional Reports**: Generate polished DOCX reports with charts and recommendations
- **Audit History**: SQLite database tracks audits over time for trend analysis
- **Consistency Testing**: Run multiple queries to check AI response consistency
- **Gap Analysis**: Identifies common themes and root causes of inaccuracies
- **Actionable Recommendations**: AI-generated suggestions prioritized by impact

### User Interfaces
- **🌐 Web Interface**: Professional browser-based dashboard with trend charts
- **🖥️ CLI Interface**: Beautiful terminal UI for power users and automation
- **📊 Interactive Dashboards**: Visualize score trends and track quarterly improvements
- **🏢 Company-Specific Databases**: Each client gets isolated database for data privacy
- **📄 Document Upload**: Upload PDF/DOCX/TXT files to auto-extract company information
- **🌍 Website Scraping**: Import company data directly from websites with AI extraction
- **🎨 Custom Design**: Elegant lavender, mint, and pearl white color scheme

## Requirements

- Python 3.10 or higher
- API keys for AI services (Anthropic required, OpenAI recommended)

## 🚀 Quick Deployment (3 Minutes)

**Deploy to Render.com (Recommended):**

1. **Push to GitHub** (if not already done)
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Go to Render.com**
   - Visit https://render.com
   - Sign in with GitHub (free account)

3. **Create New Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository: `AI-Accuracy-Audit-Agent`
   - Render auto-detects Python and loads `render.yaml` config

4. **Add Environment Variables**
   - `ANTHROPIC_API_KEY` - Your Anthropic API key (required)
   - `OPENAI_API_KEY` - Your OpenAI API key (required)
   - `SECRET_KEY` - Auto-generate or create random string

5. **Configure Persistent Disk**
   - Scroll to "Disks" section
   - Add Disk:
     - Name: `audit-data`
     - Mount Path: `/opt/render/project/src/data`
     - Size: 1 GB (free tier)

6. **Deploy!**
   - Click "Create Web Service"
   - Wait 2-3 minutes for deployment
   - Your app will be live at `https://your-app.onrender.com`

7. **Login**
   - Username: `admin`
   - Password: `admin123`
   - **⚠️ Change password in production** (edit `web/app.py` line 56)

**📚 Detailed Instructions:** See `DEPLOY_QUICK_START.md` for screenshots and troubleshooting.

---

## Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/AI-Accuracy-Audit-Agent.git
cd AI-Accuracy-Audit-Agent
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
# Copy the example file
cp .env.example .env

# Edit .env with your API keys
# REQUIRED: ANTHROPIC_API_KEY (for scoring and analysis)
# RECOMMENDED: OPENAI_API_KEY (for ChatGPT testing)
```

## Quick Start

### Option 1: Web Interface (Recommended)

```bash
# Start the web server
python web/app.py

# Open browser to http://localhost:5000
# Login: admin / admin123
# Click "New Audit" and follow the form
```

**See WEB_INTERFACE.md for complete web documentation.**

### Option 2: Command Line Interface

```bash
python -m src.cli new
```

This launches the interactive setup wizard that will:
1. Collect company information
2. Select test questions (with industry-specific templates)
3. Choose AI systems to test
4. Configure audit settings
5. Run the audit automatically
6. Generate a professional report

### View Audit History

```bash
# View all audits
python -m src.cli history

# View audits for specific client
python -m src.cli history --client "Company Name"
```

### List All Clients

```bash
python -m src.cli clients
```

### Compare Two Audits

```bash
python -m src.cli compare --audit-ids "AUDIT-20240115-abc123,AUDIT-20240415-def456"
```

### Quick Test a Question

```bash
python -m src.cli test "What is your company's return policy?"

# Test specific systems only
python -m src.cli test "What are your pricing plans?" --systems "chatgpt,claude"
```

### View Statistics

```bash
python -m src.cli stats
```

## Project Structure

```
AI-Accuracy-Audit-Agent/
├── src/
│   ├── cli.py                    # Main CLI entry point
│   ├── core/
│   │   ├── models.py             # Data models
│   │   ├── auditor.py            # Main audit engine
│   │   ├── scorer.py             # Accuracy scoring
│   │   └── database.py           # SQLite operations
│   ├── testers/
│   │   └── ai_testers.py         # AI system interfaces
│   ├── ui/
│   │   └── terminal_ui.py        # Interactive prompts
│   ├── reports/
│   │   └── report_generator.py   # DOCX report generation
│   └── config/
│       └── settings.py           # Configuration
├── output/                       # Organized by company/date
│   ├── _system_logs/             # System logs
│   ├── Acme_Software/
│   │   └── 2024-01-24/
│   │       ├── AI_Accuracy_Audit_Report.docx
│   │       └── audit_log.log
│   └── [other companies...]
├── data/                         # SQLite database
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment template
└── README.md                     # This file
```

## How It Works

### 1. Interactive Configuration
The CLI guides you through setting up an audit:
- Enter company details (name, industry, website, products)
- Select from industry-specific question templates
- Add custom questions
- Provide expected answers (ground truth)
- Choose which AI systems to test

### 2. Multi-System Testing
The engine queries each AI system with every question:
- Includes company context for accurate responses
- Supports multiple runs per question for consistency testing
- Implements retry logic and rate limiting
- Captures full responses with metadata

### 3. Intelligent Scoring
Each response is scored using a hybrid approach:
- **Semantic Similarity** (30%): Embedding-based similarity to expected answer
- **Factual Accuracy** (70%): Claude analyzes for factual errors, missing info, and outdated data
- Identifies specific issues and provides assessments

### 4. Analysis & Recommendations
The system analyzes all results to:
- Calculate overall accuracy scores
- Compare performance across AI systems
- Identify common themes in knowledge gaps
- Generate prioritized, actionable recommendations
- Estimate effort and timeline for fixes

### 5. Professional Reporting
Generates a comprehensive DOCX report with:
- Executive summary
- Visual score indicators
- Detailed findings for each question
- Gap analysis
- AI system comparison
- Priority recommendations
- Historical trend comparison (if repeat client)

### 6. Historical Tracking
All audits are stored in SQLite database:
- Track improvements over time
- Compare quarter-over-quarter results
- Maintain client history
- Enable trend analysis

### 7. Organized Outputs
All files are organized by company and date:
```
output/
├── Acme_Software/
│   ├── 2024-01-24/
│   │   ├── AI_Accuracy_Audit_Report.docx
│   │   └── audit_log.log
│   └── 2024-04-15/
│       ├── AI_Accuracy_Audit_Report.docx
│       └── audit_log.log
```
- Easy to find any client's audit
- Historical audits grouped together
- Self-contained audit folders
- Clean, professional organization

See **OUTPUT_STRUCTURE.md** for complete details.

## Configuration

### API Keys

Required API keys in `.env`:

- **ANTHROPIC_API_KEY**: Required for scoring and analysis (Claude Sonnet 4.5)
- **OPENAI_API_KEY**: Required for ChatGPT testing
- **PERPLEXITY_API_KEY**: Optional, uses OpenAI key if not provided
- **GOOGLE_API_KEY**: Optional, for Gemini testing

### Scoring Weights

Adjust in `src/config/settings.py`:
```python
SEMANTIC_SIMILARITY_WEIGHT = 0.3
FACTUAL_ACCURACY_WEIGHT = 0.7
```

### Industry Question Templates

Add custom templates in `src/config/settings.py`:
```python
INDUSTRY_QUESTION_TEMPLATES = {
    "Your Industry": [
        "Question 1 for {company}",
        "Question 2 for {company}",
    ]
}
```

## Score Categories

- **90-100%**: Excellent - Highly accurate information
- **80-89%**: Good - Mostly accurate with minor gaps
- **61-79%**: Moderate Concern - Some inaccuracies or significant gaps
- **41-60%**: Significant Concern - Multiple inaccuracies or major gaps
- **0-40%**: Critical - Mostly incorrect or completely off-topic

## Examples

### Example 1: SaaS Company Audit
```bash
python -m src.cli new

# Follow prompts:
Company name: Acme Software
Industry: SaaS / Software
Website: https://acmesoftware.com
Description: Project management software for remote teams

# Select questions:
- What is Acme Software?
- What are Acme Software's main features?
- How much does Acme Software cost?
- What integrations does Acme Software support?

# Provide expected answers for each question
# Select AI systems: ChatGPT, Claude, Perplexity
# Run audit and receive professional report
```

### Example 2: Quick Question Test
```bash
python -m src.cli test "What are the business hours?"

# Output shows responses from all configured AI systems
# Compare accuracy across different AIs instantly
```

### Example 3: View Client Progress
```bash
# List all audits for a client
python -m src.cli history --client "Acme Software"

# Compare Q1 vs Q2 audit
python -m src.cli compare --audit-ids "AUDIT-20240115-abc123,AUDIT-20240415-def456"

# Shows score improvement and trend
```

## Troubleshooting

### "ANTHROPIC_API_KEY not set"
- Make sure you have a `.env` file in the project root
- Verify your Anthropic API key is valid
- The key should start with `sk-ant-`

### "Error querying AI system"
- Check your API keys are valid
- Verify you have API credits/quota remaining
- Check your internet connection
- Review logs in `logs/` directory

### "Module not found" errors
- Ensure you're running from the project root directory
- Activate your virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`

### Slow performance
- Reduce `consistency_runs` in audit settings
- Test fewer AI systems
- Check your API rate limits
- Review network connectivity

## Cost Estimates

API costs vary by usage:

- **Claude (Anthropic)**: ~$0.01-0.02 per question scored
- **ChatGPT (OpenAI)**: ~$0.005-0.01 per question
- **Perplexity**: ~$0.01-0.02 per question

**Estimated cost per audit**: $2-5 for 20 questions across 3 AI systems

These costs are negligible compared to the $750-$1,500 audit service fee.

## Advanced Usage

### Custom AI System Integration

To add a new AI system, create a new tester class in `src/testers/ai_testers.py`:

```python
class NewAITester(AISystemTester):
    def __init__(self):
        super().__init__(AISystemType.NEW_AI)

    async def query(self, question: str, context: Optional[str] = None) -> AIResponse:
        # Implement API call
        pass
```

### Custom Scoring Logic

Modify `AccuracyScorer` in `src/core/scorer.py` to adjust scoring algorithm.

### Database Queries

Access the database directly:
```python
from src.core.database import AuditDatabase

db = AuditDatabase()
audits = db.get_client_audits("Company Name")
```

## Contributing

This is a commercial tool. For enterprise licensing or custom development, contact the author.

## License

Proprietary - All rights reserved

## Support

For issues, questions, or feature requests:
- Create an issue on GitHub
- Contact: [your-email@example.com]

## Roadmap

- [ ] PDF report export
- [ ] Web dashboard for viewing audits
- [ ] Email report delivery
- [ ] Scheduled recurring audits
- [ ] Multi-language support
- [ ] Custom branding for reports
- [ ] API endpoint for integration
- [ ] Screenshot capture from AI web interfaces
- [ ] Gemini and Bing Copilot API integration

## Changelog

### Version 1.0.0 (2024-01-24)
- Initial release
- Multi-AI testing (ChatGPT, Claude, Perplexity)
- Interactive CLI setup
- Hybrid scoring system
- Professional DOCX reports
- SQLite database for history
- Gap analysis and recommendations

---

**Built with Claude Code** - Making AI accuracy audits simple and effective.
