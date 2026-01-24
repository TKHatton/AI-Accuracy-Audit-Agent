# Project Structure

## Complete File Tree

```
AI-Accuracy-Audit-Agent/
├── .env.example              # Environment variables template
├── .gitignore               # Git ignore rules
├── README.md                # Full documentation
├── QUICKSTART.md           # Quick start guide
├── PROJECT_STRUCTURE.md    # This file
├── requirements.txt         # Python dependencies
├── setup.py                # Package installation config
│
├── data/                   # SQLite database storage
│   ├── .gitkeep
│   └── audits.db           # (created at runtime)
│
├── reports/                # Generated audit reports
│   ├── .gitkeep
│   └── *.docx              # (created at runtime)
│
├── logs/                   # Application logs
│   ├── .gitkeep
│   └── audit_*.log         # (created at runtime)
│
├── tests/                  # Unit tests (future)
│   └── .gitkeep
│
└── src/                    # Main source code
    ├── __init__.py
    ├── cli.py              # CLI entry point
    │
    ├── config/             # Configuration
    │   ├── __init__.py
    │   └── settings.py     # Settings, prompts, templates
    │
    ├── core/               # Core business logic
    │   ├── __init__.py
    │   ├── models.py       # Data models (dataclasses)
    │   ├── auditor.py      # Main audit orchestration
    │   ├── scorer.py       # Accuracy scoring engine
    │   └── database.py     # SQLite operations
    │
    ├── testers/            # AI system interfaces
    │   ├── __init__.py
    │   └── ai_testers.py   # ChatGPT, Claude, Perplexity testers
    │
    ├── ui/                 # User interface
    │   ├── __init__.py
    │   └── terminal_ui.py  # Interactive terminal prompts
    │
    └── reports/            # Report generation
        ├── __init__.py
        └── report_generator.py  # DOCX report creation
```

## Module Descriptions

### `src/cli.py`
Main command-line interface using Click. Provides commands:
- `new` - Start new audit
- `history` - View audit history
- `clients` - List all clients
- `compare` - Compare two audits
- `stats` - View statistics
- `test` - Quick test a question

### `src/config/settings.py`
Configuration management:
- API keys loading from .env
- Directory paths
- Scoring weights
- Analysis prompts for Claude
- Industry-specific question templates
- Report styling

### `src/core/models.py`
Data models (dataclasses):
- `CompanyProfile` - Client information
- `TestQuestion` - Question with expected answer
- `AIResponse` - Response from AI system
- `AccuracyScore` - Scoring results
- `QuestionResult` - Complete results for one question
- `AuditReport` - Complete audit with all data
- `Recommendation` - Actionable recommendation
- `GapAnalysis` - Gap analysis results

### `src/core/auditor.py`
Main audit orchestration engine:
- `AuditEngine` class runs complete audit workflow
- Coordinates testing, scoring, analysis, reporting
- Handles database storage
- Provides query methods for history/stats

### `src/core/scorer.py`
Accuracy scoring system:
- `AccuracyScorer` - Scores individual responses
- Combines semantic similarity + AI analysis
- Analyzes consistency across multiple runs
- `ReportAnalyzer` - Generates recommendations and gap analysis

### `src/core/database.py`
SQLite database operations:
- Schema initialization
- CRUD operations for clients and audits
- Query methods for history and statistics
- Supports historical comparisons

### `src/testers/ai_testers.py`
AI system testing interfaces:
- `AISystemTester` - Base class
- `ClaudeTester` - Anthropic Claude API
- `ChatGPTTester` - OpenAI ChatGPT API
- `PerplexityTester` - Perplexity API
- `SimulatedTester` - Fallback for systems without API
- `MultiSystemTester` - Orchestrates testing across multiple systems
- `AISystemFactory` - Creates appropriate testers

### `src/ui/terminal_ui.py`
Interactive terminal UI:
- `AuditConfigCollector` - Collects audit configuration
- Beautiful styled prompts using questionary and rich
- Guides user through setup process
- Validates inputs in real-time

### `src/reports/report_generator.py`
Professional report generation:
- Creates DOCX reports using python-docx
- Professional styling and formatting
- Score visualizations
- Detailed findings tables
- Gap analysis sections
- Recommendations with priorities

## Data Flow

1. **User Input** → `terminal_ui.py` collects configuration
2. **Testing** → `auditor.py` orchestrates `ai_testers.py` to query AI systems
3. **Scoring** → `scorer.py` evaluates responses for accuracy
4. **Analysis** → `scorer.py` generates recommendations and gap analysis
5. **Storage** → `database.py` saves audit to SQLite
6. **Reporting** → `report_generator.py` creates DOCX report
7. **Output** → User receives report file and audit ID

## Key Features

### 1. Modular Architecture
- Clear separation of concerns
- Easy to extend with new AI systems
- Pluggable scoring algorithms
- Flexible report formats

### 2. Error Handling
- Retry logic for API calls (exponential backoff)
- Graceful degradation (continues if one system fails)
- Comprehensive logging
- User-friendly error messages

### 3. Production Ready
- SQLite database for persistence
- Transaction management
- Input validation
- Rate limiting
- Proper logging

### 4. Professional Quality
- Type hints throughout
- Docstrings for all classes/functions
- Consistent code style
- Clean imports
- Dataclasses for type safety

## Installation Modes

### Development Mode
```bash
pip install -e .
# Editable install, can modify code
```

### Production Mode
```bash
pip install .
# Standard install
```

### CLI Command (after install)
```bash
ai-audit new        # Instead of python -m src.cli new
ai-audit history    # Instead of python -m src.cli history
```

## Configuration Points

### API Keys (.env)
```
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
PERPLEXITY_API_KEY=pplx-...
```

### Scoring Weights (settings.py)
```python
SEMANTIC_SIMILARITY_WEIGHT = 0.3
FACTUAL_ACCURACY_WEIGHT = 0.7
```

### Report Styling (settings.py)
```python
REPORT_BRANDING = {
    "primary_color": "#007BFF",
    "secondary_color": "#6C757D",
    ...
}
```

### Question Templates (settings.py)
```python
INDUSTRY_QUESTION_TEMPLATES = {
    "SaaS / Software": [...],
    "E-commerce / Retail": [...],
    ...
}
```

## Database Schema

### Tables
1. **clients** - Company profiles
2. **audits** - Audit metadata
3. **test_results** - Question results
4. **ai_responses** - Individual AI responses
5. **recommendations** - Generated recommendations
6. **gap_analysis** - Gap analysis data

## Extension Points

### Adding New AI System
1. Add enum to `AISystemType` in `models.py`
2. Create tester class in `ai_testers.py`
3. Register in `AISystemFactory`
4. Add to UI selection in `terminal_ui.py`

### Custom Scoring Algorithm
1. Modify `AccuracyScorer.score_response()` in `scorer.py`
2. Adjust weights in `settings.py`
3. Update prompts if using AI analysis

### Custom Report Format
1. Extend `ReportGenerator` in `report_generator.py`
2. Add new export methods (PDF, HTML, etc.)
3. Add CLI command in `cli.py`

## Testing Strategy

### Manual Testing
```bash
# Quick test
python -m src.cli test "What is your company?"

# Full audit with minimal questions
python -m src.cli new
# (select 2-3 questions only)
```

### Unit Tests (future)
```bash
pytest tests/
```

## Performance Considerations

### API Rate Limits
- `RATE_LIMIT_DELAY` between API calls
- Retry with exponential backoff
- Concurrent requests avoided

### Database
- Indexes on frequently queried fields
- Transaction batching for writes
- Connection pooling with context managers

### Memory
- Streaming large datasets
- Lazy loading of embeddings model
- Efficient data structures

## Security

### API Keys
- Stored in .env (not committed)
- Loaded via python-dotenv
- Never logged or exposed

### Database
- SQL injection prevention (parameterized queries)
- Transaction isolation
- Input sanitization

### Data Privacy
- Local SQLite database
- No data sent to third parties (except AI APIs)
- Audit data stays on your machine

---

**Ready to use?** See `QUICKSTART.md` for setup instructions.
