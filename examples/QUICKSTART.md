# Lucid SDK - Quick Start Guide

This guide will help you get started with Lucid SDK using the example data.

## Step 1: Install Dependencies

```bash
cd "/Users/namojperiakumar/Desktop/Lucid SDK"
pip install -r requirements.txt
```

## Step 2: Initialize Lucid SDK

```bash
# Create a test project directory
mkdir -p examples/demo-project
cd examples/demo-project

# Initialize Lucid
python ../../lucid_cli.py init
```

## Step 3: Ingest Sample Logs

```bash
# Ingest JSON logs
python ../../lucid_cli.py ingest --log-file ../sample-logs/app.jsonl

# Ingest plaintext logs
python ../../lucid_cli.py ingest --log-file ../sample-logs/server.log
```

## Step 4: Run Analysis

```bash
# Analyze the ingested data
python ../../lucid_cli.py analyze
```

## Step 5: View the Report

```bash
# View in console
python ../../lucid_cli.py report

# Generate markdown report
python ../../lucid_cli.py report --format markdown --output ./lucid-report.md

# Generate JSON report
python ../../lucid_cli.py report --format json --output ./report.json

# Generate HTML report
python ../../lucid_cli.py report --format html --output ./report.html
```

## Step 6: Launch Web Dashboard

```bash
# Start the web server
python ../../lucid_cli.py web --port 8080

# Open http://localhost:8080 in your browser
```

## Expected Results

After running the analysis on the sample data, you should see:

### Error Findings
- **Recurring database connection failures** (5 occurrences)
- **Connection pool exhaustion** (3 occurrences)

### Performance Findings
- **Slow `/api/products` endpoint** (average 2.1s)
- **Slow `/api/search` endpoint** (2.2s)

### UX Friction
- **Error hotspot at `/api/checkout`** (multiple payment and database failures)

## Next Steps

1. Try adding your own project's logs
2. Customize the analysis rules in `analysis/rules/`
3. Adjust thresholds and confidence scoring in `analysis/scoring.py`
4. Add OpenAI integration for enhanced recommendations (requires API key)

## Troubleshooting

**Issue:** `ModuleNotFoundError`
**Solution:** Make sure you've installed all dependencies: `pip install -r requirements.txt`

**Issue:** `Lucid SDK not initialized`
**Solution:** Run `lucid init` in your project directory first

**Issue:** `No data to analyze`
**Solution:** Make sure you've ingested logs using `lucid ingest` before running `lucid analyze`
