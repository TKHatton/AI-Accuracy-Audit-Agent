# Quick Start Guide

Get your first AI accuracy audit running in 5 minutes.

## Step 1: Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

## Step 2: Set Up API Keys

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# Minimum required: ANTHROPIC_API_KEY
```

Get API keys:
- **Anthropic (Required)**: https://console.anthropic.com/
- **OpenAI (Recommended)**: https://platform.openai.com/

## Step 3: Run Your First Audit

```bash
python -m src.cli new
```

### Follow the Interactive Prompts:

**Company Information:**
- Company name: `Test Company Inc`
- Industry: `SaaS / Software`
- Website: `https://testcompany.com`
- Description: `AI-powered project management tool`

**Test Questions:**
- Select 5-10 template questions OR add custom ones
- Provide expected answers for each

**AI Systems:**
- Select which systems to test (ChatGPT, Claude, Perplexity)

**Settings:**
- Accuracy threshold: `80`
- Consistency runs: `1` (use 3+ for production audits)
- Screenshots: `No` (for quick test)

## Step 4: View Results

The audit will:
1. Test each question across selected AI systems
2. Score responses using hybrid accuracy algorithm
3. Generate gap analysis and recommendations
4. Create a professional DOCX report in `reports/`
5. Save results to SQLite database

**Your report will be saved as:**
```
reports/AI_Audit_Test_Company_Inc_20240124.docx
```

## Step 5: Explore Other Commands

```bash
# View audit history
python -m src.cli history

# List all clients
python -m src.cli clients

# View statistics
python -m src.cli stats

# Quick test a single question
python -m src.cli test "What is your company's main product?"
```

## Example Test Questions

For a **SaaS Company**:
1. What is [Company Name]?
2. What are the main features of [Company]'s product?
3. How much does [Company] cost?
4. What integrations does [Company] support?
5. Who are [Company]'s main competitors?

For an **E-commerce Business**:
1. What products does [Company] sell?
2. What is [Company]'s return policy?
3. Does [Company] ship internationally?
4. What payment methods does [Company] accept?
5. Does [Company] have physical stores?

## Expected Results

After running the audit, you'll see:

```
✓ Audit Complete!

Output Directory: C:\...\output\Test_Company_Inc\2024-01-24
  - Report: AI_Accuracy_Audit_Report.docx
  - Log: audit_log.log

Audit ID: AUDIT-20240124-abc12345
Overall Score: 75.3%
```

Open the DOCX report to see:
- Executive summary with overall score
- Detailed findings for each question
- Gap analysis (common themes, root causes, quick wins)
- AI system comparison
- Priority recommendations

## Next Steps

1. **Customize for Your Client:**
   - Add industry-specific questions
   - Provide detailed expected answers
   - Run with `consistency_runs: 3` for production

2. **Track Progress:**
   - Run quarterly audits for the same client
   - Use `compare` command to see improvements
   - Track score trends over time

3. **Generate Value:**
   - Use reports in client meetings
   - Implement quick-win recommendations
   - Monitor AI accuracy improvements

## Troubleshooting

**"ANTHROPIC_API_KEY not set"**
- Check your `.env` file exists
- Verify the key is correct
- Ensure `.env` is in project root

**"Module not found"**
- Run from project root directory
- Activate virtual environment
- Reinstall: `pip install -r requirements.txt`

**Slow performance**
- Reduce consistency runs
- Test fewer AI systems
- Check API rate limits

## Tips for Best Results

1. **Write Clear Expected Answers:**
   - Be specific and factual
   - Include key details
   - Use 2-3 sentences minimum

2. **Test Critical Questions:**
   - Focus on business-critical information
   - Include pricing, features, contact info
   - Test common customer questions

3. **Run Regular Audits:**
   - Quarterly audits show trends
   - Track improvements over time
   - Identify new accuracy gaps

4. **Act on Recommendations:**
   - Start with "Quick Wins"
   - Address Critical priority items
   - Monitor score improvements

## Getting Help

- Read full documentation: `README.md`
- Check logs: `logs/` directory
- Review examples: `tests/` directory
- Report issues: GitHub Issues

---

**Ready to start?** Run `python -m src.cli new` now!
