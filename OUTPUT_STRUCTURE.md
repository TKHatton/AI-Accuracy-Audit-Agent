# Output Organization

All audit outputs are organized by company name and date in the `output/` directory.

## Directory Structure

```
output/
├── _system_logs/                    # System logs (non-audit commands)
│   └── system_20240124_143022.log
│
├── Acme_Software/                   # Company folder
│   ├── 2024-01-24/                  # Audit date folder
│   │   ├── AI_Accuracy_Audit_Report.docx
│   │   └── audit_log.log
│   ├── 2024-04-15/                  # Second audit
│   │   ├── AI_Accuracy_Audit_Report.docx
│   │   └── audit_log.log
│   └── 2024-07-20/                  # Third audit
│       ├── AI_Accuracy_Audit_Report.docx
│       └── audit_log.log
│
├── Beta_Corporation/
│   └── 2024-01-15/
│       ├── AI_Accuracy_Audit_Report.docx
│       └── audit_log.log
│
└── Tech_Startup_Inc/
    ├── 2024-02-01/
    │   ├── AI_Accuracy_Audit_Report.docx
    │   └── audit_log.log
    └── 2024-05-01/
        ├── AI_Accuracy_Audit_Report.docx
        └── audit_log.log
```

## Benefits

### 1. **Easy to Navigate**
Find any client's audit by simply browsing to their folder.

```bash
# Find all audits for Acme Software
output/Acme_Software/

# Find specific audit by date
output/Acme_Software/2024-01-24/
```

### 2. **Historical Tracking**
All audits for a company are grouped together, making quarterly comparisons easy.

```bash
# Compare Q1 vs Q2 audits
output/Acme_Software/2024-01-24/  # Q1
output/Acme_Software/2024-04-15/  # Q2
```

### 3. **Self-Contained Audits**
Each audit date folder contains everything for that audit:
- Report (DOCX)
- Logs (for debugging)
- Future: raw data exports, charts, etc.

### 4. **Clean Organization**
No more cluttered root directories with hundreds of files. Everything is organized hierarchically.

## File Descriptions

### Per-Audit Files

#### `AI_Accuracy_Audit_Report.docx`
The main deliverable - professional DOCX report containing:
- Executive summary
- Overall accuracy score
- Detailed findings
- Gap analysis
- System comparison
- Priority recommendations

#### `audit_log.log`
Detailed execution log for this specific audit:
- All operations performed
- API calls made
- Timing information
- Errors/warnings
- Debug information

## Naming Conventions

### Company Folders
- Spaces replaced with underscores: `Acme Software` → `Acme_Software`
- Special characters removed: `Tech/Startup, Inc.` → `Tech_Startup_Inc`
- Alphanumeric and hyphens only

### Date Folders
- ISO format: `YYYY-MM-DD`
- Example: `2024-01-24`
- Always uses the audit date (not current date)

## After Running an Audit

When you complete an audit, the CLI will show you the output location:

```
✓ Audit Complete!

Output Directory: C:\...\output\Acme_Software\2024-01-24
  - Report: AI_Accuracy_Audit_Report.docx
  - Log: audit_log.log

Audit ID: AUDIT-20240124-a3f8b2c9
Overall Score: 78.5%
```

## Finding Outputs

### Option 1: Direct Navigation
```bash
cd output/Acme_Software/2024-01-24
start AI_Accuracy_Audit_Report.docx  # Windows
# or
open AI_Accuracy_Audit_Report.docx   # Mac
```

### Option 2: File Explorer
1. Open `output/` folder
2. Navigate to company folder
3. Navigate to date folder
4. Open report

### Option 3: CLI Commands
```bash
# View audit history (shows all audits)
python -m src.cli history

# View specific client's audits
python -m src.cli history --client "Acme Software"

# Note: CLI shows database info, not file locations
# Use the output directory path shown after audit completes
```

## Working with Multiple Clients

### Example: Quarterly Audits for 3 Clients

```
output/
├── Client_A/
│   ├── 2024-01-15/    # Q1 audit
│   ├── 2024-04-15/    # Q2 audit
│   ├── 2024-07-15/    # Q3 audit
│   └── 2024-10-15/    # Q4 audit
│
├── Client_B/
│   ├── 2024-01-20/    # Q1 audit
│   └── 2024-04-20/    # Q2 audit
│
└── Client_C/
    └── 2024-02-01/    # Q1 audit
```

### Bulk Operations

```bash
# Find all reports for a client
find output/Client_A -name "*.docx"

# Find all Q1 2024 audits
find output -name "2024-01-*"

# Count total audits
find output -name "AI_Accuracy_Audit_Report.docx" | wc -l

# Recent audits (last 30 days)
find output -type f -name "*.docx" -mtime -30
```

## Backup Strategy

### Recommended Approach

```bash
# Backup entire output directory
tar -czf audit_backup_20240124.tar.gz output/

# Or use cloud sync
# Option 1: OneDrive/Dropbox - put project in synced folder
# Option 2: Git LFS for large files
# Option 3: Dedicated backup software
```

### What to Backup
- ✅ `output/` - All reports and logs
- ✅ `data/audits.db` - Database with all audit history
- ❌ `venv/` - Can be recreated
- ❌ `src/` - Code is in version control

## Sharing with Clients

### Option 1: Single Audit
```bash
# Zip the specific audit folder
cd output/Acme_Software
zip -r Acme_Software_Audit_2024-01-24.zip 2024-01-24/

# Send the zip file to client
```

### Option 2: All Audits for Client
```bash
# Zip entire client folder
cd output
zip -r Acme_Software_All_Audits.zip Acme_Software/
```

### Option 3: Just the Report
```bash
# Email just the DOCX file
# It's self-contained and professional
```

## Advanced: Custom Export Location

If you want to customize where outputs go, you can modify:

**File:** `src/config/settings.py`

```python
# Change base output directory
OUTPUT_DIR = BASE_DIR / "output"

# Or use absolute path
OUTPUT_DIR = Path("C:/MyAudits")

# Or use environment variable
OUTPUT_DIR = Path(os.getenv("AUDIT_OUTPUT_DIR", BASE_DIR / "output"))
```

## Troubleshooting

### Can't find report after audit
**Check:**
1. Look at CLI output - it shows the exact path
2. Navigate to `output/CompanyName/Date/`
3. Check if audit completed successfully (no errors)

### Permission denied
**Solution:**
```bash
# Windows: Run as administrator
# Mac/Linux: Check folder permissions
chmod -R 755 output/
```

### Folder name looks weird
**Explanation:**
- Special characters are sanitized for filesystem compatibility
- `Acme & Co. / Software` becomes `Acme__Co_Software`
- This is normal and prevents filesystem errors

## Database vs. Files

### Database (`data/audits.db`)
- Stores structured audit data
- Used for history, comparisons, statistics
- Queried by CLI commands

### Files (`output/`)
- Human-readable reports (DOCX)
- Detailed logs for debugging
- Easy to share and archive

**Both are important!** The database enables the CLI features, while files are what you deliver to clients.

---

## Quick Reference

| Command | Output Location |
|---------|-----------------|
| `python -m src.cli new` | `output/CompanyName/YYYY-MM-DD/` |
| Report file | `AI_Accuracy_Audit_Report.docx` |
| Log file | `audit_log.log` |
| Database | `data/audits.db` |
| System logs | `output/_system_logs/` |

**Need the old structure?** You can customize `get_company_output_dir()` in `src/config/settings.py`
