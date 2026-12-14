# Week 06 — Configuration & Secrets

## Overview

This week's assignment focuses on configuration management, environment variables, secret handling, dependency management, logging, and command-line configuration in Python.

The project demonstrates how to manage application settings from multiple sources and how to protect sensitive information.

## Project Structure

```text
week-06/
├── .env
├── .env.example
├── config.yaml
├── report.py
└── README.md

requirements.txt
```

## 1. Dependencies Management

Created a root-level `requirements.txt` file with pinned dependencies using `==`.

### requirements.txt

```text
python-dotenv==1.0.1
PyYAML==6.0.2
```

### Fresh Virtual Environment Test

Created a completely new virtual environment to verify that the project dependencies can be installed from scratch.

**Commands:**

```bash
python3 -m venv .venv-test
source .venv-test/bin/activate
pip install -r requirements.txt
python3 -c "import yaml, dotenv; print('both imported')"
deactivate
rm -rf .venv-test
```

**Output:**

```text
Successfully installed PyYAML-6.0.2 python-dotenv-1.0.1
both imported
```

Both dependencies were successfully installed and imported in a fresh virtual environment.

## 2. YAML Configuration

Created `config.yaml` to store default report settings.

### config.yaml

```yaml
source: "module-06/data/sales_week3.csv"
top: 5
by: "revenue"
group: "item"
include_cancelled: false
log_level: "WARNING"
```

The configuration file is loaded using `yaml.safe_load()`.

This keeps application settings separate from the Python code.

## 3. Environment Variables & Secrets

Created two environment files:

- `.env.example` — example environment variables.
- `.env` — local environment variables containing the API key.

### .env.example

```env
REPORT_SOURCE=module-06/data/sales_week3.csv
REPORT_TOP=5
REPORT_BY=revenue
REPORT_GROUP=item
REPORT_INCLUDE_CANCELLED=false
REPORT_LOG_LEVEL=WARNING
THELAGARI_API_KEY=sk-demo-0000-not-a-real-key-3f9a
```

### API Key Masking

Used `python-dotenv` to load the API key from `.env`.

The API key is displayed in masked format:

```text
API key: sk-demo...3f9a
```

Only the first 7 characters and last 4 characters are displayed.

The full API key is not printed.

## 4. Configuration Precedence

Implemented configuration precedence in the following order:

```text
Built-in Defaults < YAML Config < Environment Variables < CLI Flags
```

The last configuration source takes priority over the previous sources.

### Test 1 — CLI Overrides Environment

**Command:**

```bash
REPORT_TOP=3 python3 week-06/report.py --top 2 --log-level DEBUG
```

**DEBUG Output:**

```text
Setting top = 2 [from CLI]
```

**Result:**

The CLI value `2` overrides the environment variable value `3`.

### Test 2 — Environment Overrides YAML

**Command:**

```bash
REPORT_TOP=3 python3 week-06/report.py --log-level DEBUG
```

**DEBUG Output:**

```text
Setting top = 3 [from environment]
```

**Result:**

The environment variable value `3` overrides the YAML configuration value `5`.

### Test 3 — CLI Has the Highest Priority

**Command:**

```bash
REPORT_TOP=3 python3 week-06/report.py --top 2 --log-level DEBUG
```

**DEBUG Output:**

```text
Setting top = 2 [from CLI]
```

**Result:**

The CLI value `2` overrides the environment variable value `3`.

### Configuration Source Debugging

Added DEBUG-level logging to show where each configuration setting comes from.

Example:

```text
DEBUG Setting source = module-06/data/sales_week3.csv [from environment]
DEBUG Setting top = 5 [from environment]
DEBUG Setting by = revenue [from environment]
DEBUG Setting group = item [from environment]
DEBUG Setting include_cancelled = False [from environment]
DEBUG Setting log_level = DEBUG [from CLI]
```

This makes configuration troubleshooting easier.

## 5. Git Ignore & Secret Protection

Added `.env` to the project's `.gitignore` file.

### Verification Command

```bash
git check-ignore -v week-06/.env
```

**Output:**

```text
.gitignore:8:.env week-06/.env
```

### Git Status Verification

```bash
git status --short --untracked-files=all
```

**Output:**

```text
?? requirements.txt
?? week-06/.env.example
?? week-06/config.yaml
?? week-06/report.py
```

The `.env` file is excluded from Git, while `.env.example` remains available for version control.

A screenshot of the Git status verification is included in the assignment submission.

## 6. Final Report Verification

Executed the report with DEBUG logging enabled:

```bash
python3 week-06/report.py --log-level DEBUG
```

**Report Output:**

| Item | Revenue (BDT) |
|---|---:|
| Ilish 1kg | 4560.00 |
| Miniket Chal 5kg | 4341.75 |
| Apel 1kg | 1657.50 |
| Soybean Oil 2L | 1400.00 |
| Chaa Pata 400g | 696.75 |

**Summary:**

- Valid rows counted: 17
- Dropped rows: 6
- Cancelled rows: 1
- Total revenue: BDT 14,030.75

## 7. What I Learned

Through this assignment, I learned:

- How to manage Python dependencies using `requirements.txt`.
- How to create and test a fresh virtual environment.
- How to load YAML configuration using `yaml.safe_load()`.
- How to use environment variables with `python-dotenv`.
- How to protect API keys using masking.
- How to prevent secret files from being committed to Git.
- How to implement configuration precedence.
- How to use CLI arguments to override configuration values.
- How DEBUG logging helps identify configuration sources.

## 8. Assignment Checklist

- [x] 2a — Created pinned `requirements.txt`.
- [x] 2a — Tested installation in a fresh virtual environment.
- [x] 2a — Verified both dependencies can be imported.
- [x] 2b — Created `config.yaml`.
- [x] 2b — Used `yaml.safe_load()`.
- [x] 2c — Created `.env.example`.
- [x] 2c — Created `.env` and loaded the API key.
- [x] 2c — Displayed the API key in masked format.
- [x] 2c — Added `.env` to `.gitignore`.
- [x] 2c — Verified Git ignore behavior.
- [x] 2d — Implemented configuration precedence.
- [x] 2d — Tested CLI and environment overrides.
- [x] 2d — Added DEBUG-level configuration source logging.

---

**Week 06 — Level 2: Configuration & Secrets**  
Ostad Data Engineering Bootcamp — Batch 01
