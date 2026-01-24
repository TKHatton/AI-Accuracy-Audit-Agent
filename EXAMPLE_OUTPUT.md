# Example Output Structure

This shows exactly what your file system will look like after running audits.

## After First Audit

**Command:**
```bash
python -m src.cli new
# Company: Acme Software
# Date: 2024-01-24
```

**Result:**
```
AI-Accuracy-Audit-Agent/
├── output/
│   └── Acme_Software/
│       └── 2024-01-24/
│           ├── AI_Accuracy_Audit_Report.docx    ← Your report
│           └── audit_log.log                     ← Debug logs
└── data/
    └── audits.db                                 ← Database
```

**CLI Output:**
```
✓ Audit Complete!

Output Directory: C:\Users\...\output\Acme_Software\2024-01-24
  - Report: AI_Accuracy_Audit_Report.docx
  - Log: audit_log.log

Audit ID: AUDIT-20240124-a3f8b2c9
Overall Score: 78.5%
```

## After Second Audit (Same Company, Q2)

**Command:**
```bash
python -m src.cli new
# Company: Acme Software
# Date: 2024-04-15
```

**Result:**
```
AI-Accuracy-Audit-Agent/
├── output/
│   └── Acme_Software/
│       ├── 2024-01-24/                          ← Q1 Audit
│       │   ├── AI_Accuracy_Audit_Report.docx
│       │   └── audit_log.log
│       └── 2024-04-15/                          ← Q2 Audit (NEW)
│           ├── AI_Accuracy_Audit_Report.docx
│           └── audit_log.log
└── data/
    └── audits.db
```

**Benefits:**
- All Acme Software audits in one place
- Easy to compare Q1 vs Q2
- Historical tracking built-in

## After Multiple Clients

**Commands:**
```bash
# Client 1
python -m src.cli new  # Acme Software, 2024-01-24

# Client 2
python -m src.cli new  # Beta Corp, 2024-01-15

# Client 3
python -m src.cli new  # Tech Startup Inc, 2024-02-01

# Client 1 again (quarterly)
python -m src.cli new  # Acme Software, 2024-04-24
```

**Result:**
```
AI-Accuracy-Audit-Agent/
├── output/
│   ├── _system_logs/
│   │   └── system_20240124_143022.log
│   │
│   ├── Acme_Software/
│   │   ├── 2024-01-24/
│   │   │   ├── AI_Accuracy_Audit_Report.docx
│   │   │   └── audit_log.log
│   │   └── 2024-04-24/
│   │       ├── AI_Accuracy_Audit_Report.docx
│   │       └── audit_log.log
│   │
│   ├── Beta_Corp/
│   │   └── 2024-01-15/
│   │       ├── AI_Accuracy_Audit_Report.docx
│   │       └── audit_log.log
│   │
│   └── Tech_Startup_Inc/
│       └── 2024-02-01/
│           ├── AI_Accuracy_Audit_Report.docx
│           └── audit_log.log
│
└── data/
    └── audits.db
```

## Real-World Scenario: 6-Month Client Relationship

You have 3 clients, running quarterly audits:

```
output/
├── Client_A_Industries/
│   ├── 2024-01-15/    # Q1 - Score: 72.3%
│   │   ├── AI_Accuracy_Audit_Report.docx
│   │   └── audit_log.log
│   ├── 2024-04-15/    # Q2 - Score: 78.5% ↑
│   │   ├── AI_Accuracy_Audit_Report.docx
│   │   └── audit_log.log
│   └── 2024-07-15/    # Q3 - Score: 85.2% ↑↑
│       ├── AI_Accuracy_Audit_Report.docx
│       └── audit_log.log
│
├── Client_B_Solutions/
│   ├── 2024-01-20/    # Q1 - Score: 81.0%
│   │   ├── AI_Accuracy_Audit_Report.docx
│   │   └── audit_log.log
│   └── 2024-04-20/    # Q2 - Score: 83.7% ↑
│       ├── AI_Accuracy_Audit_Report.docx
│       └── audit_log.log
│
└── Client_C_Tech/
    └── 2024-02-01/    # Q1 - Score: 68.9%
        ├── AI_Accuracy_Audit_Report.docx
        └── audit_log.log
```

**Revenue Calculation:**
- 7 audits × $1,000 avg = **$7,000 revenue**
- API costs: ~$35 total
- **Profit: $6,965** 🚀

## File Details

### AI_Accuracy_Audit_Report.docx

**Professional DOCX report containing:**

1. **Title Page**
   - Company name
   - Audit date
   - Overall score (color-coded)

2. **Executive Summary**
   - High-level overview
   - Score interpretation
   - Key metrics table
   - Trend vs. previous audit

3. **Detailed Findings**
   - 15 lowest-scoring questions
   - Expected vs actual answers
   - Specific issues identified
   - Score breakdown

4. **Gap Analysis**
   - Common themes
   - Root causes
   - Quick wins
   - Strategic gaps

5. **AI System Comparison**
   - Performance by system
   - Average scores
   - Rating categories

6. **Recommendations**
   - 10 prioritized actions
   - Effort estimates
   - Timeline suggestions
   - Expected impact

**File Size:** ~500KB - 2MB depending on content

**Compatible With:**
- Microsoft Word
- Google Docs
- LibreOffice Writer
- Apple Pages

### audit_log.log

**Detailed execution log:**

```
2024-01-24 14:30:22 - INFO - Starting audit for Acme Software
2024-01-24 14:30:23 - INFO - Loading semantic similarity model...
2024-01-24 14:30:25 - INFO - Testing question 1/10: What is Acme Software?
2024-01-24 14:30:26 - INFO - Claude query successful (attempt 1)
2024-01-24 14:30:27 - INFO - ChatGPT query successful (attempt 1)
2024-01-24 14:30:28 - INFO - Perplexity query failed (attempt 1): Rate limit
2024-01-24 14:30:30 - INFO - Perplexity query successful (attempt 2)
2024-01-24 14:30:31 - INFO - Scored response: 78.50 (semantic: 0.812, factual: 75)
...
2024-01-24 14:45:18 - INFO - Audit complete: AUDIT-20240124-a3f8b2c9
2024-01-24 14:45:18 - INFO - Overall score: 78.50%
2024-01-24 14:45:19 - INFO - Report generated: output/Acme_Software/2024-01-24/AI_Accuracy_Audit_Report.docx
```

**Use For:**
- Debugging issues
- Understanding what happened
- API call history
- Performance analysis

## Navigating Outputs

### Windows Explorer

1. Open project folder
2. Double-click `output/`
3. Double-click company folder (e.g., `Acme_Software/`)
4. Double-click date folder (e.g., `2024-01-24/`)
5. Double-click `AI_Accuracy_Audit_Report.docx`

### Command Line

```bash
# Windows
cd output\Acme_Software\2024-01-24
start AI_Accuracy_Audit_Report.docx

# Mac
cd output/Acme_Software/2024-01-24
open AI_Accuracy_Audit_Report.docx

# Linux
cd output/Acme_Software/2024-01-24
xdg-open AI_Accuracy_Audit_Report.docx
```

### Finding Specific Audits

```bash
# All audits for Acme Software
ls output/Acme_Software/

# All reports across all clients
find output -name "AI_Accuracy_Audit_Report.docx"

# Recent audits (last 30 days)
find output -name "*.docx" -mtime -30

# Specific date
ls output/*/2024-01-24/
```

## Sharing with Clients

### Option 1: Email Single Report

```bash
# Navigate to audit folder
cd output/Acme_Software/2024-01-24

# Attach to email:
AI_Accuracy_Audit_Report.docx
```

**Email Template:**
```
Subject: Q1 2024 AI Accuracy Audit Results - Acme Software

Hi [Client Name],

Attached is your Q1 2024 AI Accuracy Audit Report.

Overall Score: 78.5%

Key Highlights:
• 10 questions tested across 3 AI systems
• 3 critical issues identified
• 7 actionable recommendations provided

Please review and let me know if you have any questions.

Best regards,
[Your Name]
```

### Option 2: Share Folder (Multiple Audits)

```bash
# Zip entire client folder
cd output
zip -r Acme_Software_Audits.zip Acme_Software/

# Or use cloud storage
# Copy output/Acme_Software/ to Dropbox/OneDrive
```

### Option 3: Client Portal

```bash
# Create client-accessible folder
mkdir client_portal
cp output/Acme_Software/2024-01-24/AI_Accuracy_Audit_Report.docx client_portal/
# Upload to web server or share via link
```

## Backup Recommendations

### Daily: Database Only
```bash
cp data/audits.db backups/audits_$(date +%Y%m%d).db
```

### Weekly: Full Output
```bash
tar -czf backups/output_$(date +%Y%m%d).tar.gz output/
```

### Monthly: Complete Project
```bash
tar -czf backups/complete_$(date +%Y%m%d).tar.gz --exclude=venv output/ data/ src/
```

## Common Questions

**Q: Can I change the folder names?**
A: Yes! Edit `get_company_output_dir()` in `src/config/settings.py`

**Q: Can I put all reports in one folder?**
A: Yes, but not recommended. Modify the same function.

**Q: Where's the database?**
A: `data/audits.db` - stores all structured audit data

**Q: Can I delete old audits?**
A: Yes, but:
- Delete from database: `python -m src.cli delete --audit-id AUDIT-...`
- Delete from filesystem: Remove the date folder
- Both are independent

**Q: How much disk space?**
A: ~2MB per audit (report + logs)
- 100 audits = ~200MB
- Very manageable!

---

**See OUTPUT_STRUCTURE.md for complete documentation.**
