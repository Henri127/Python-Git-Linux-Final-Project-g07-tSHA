# ESILV MarketPulse — Final Project (`g07-tSHA`)

> **Course:** ESILV A4 — Python, Git & Linux | **Repository:** `Python-Git-Linux-Final-Project-g07-tSHA`  
> **Stack:** Python 3.12 · Git / GitHub · Linux / Bash · Yahoo Finance (`yfinance`) · Dash / Plotly · Ruff · Pytest

**MarketPulse** is our team's final project for the **ESILV A4 — Python, Git & Linux** module.

> Acquire market data for **two distinct financial instruments** (**LVMH** and **TotalEnergies**) and **one common benchmark** (**CAC 40**) from Yahoo Finance, normalize all three series to a canonical contract, compute comparative performance analytics over a **1-year daily** window, and present the results in an interactive **Dash** dashboard.

**Project Specifications:** See [`docs/PROJECT_SCOPE.md`](docs/PROJECT_SCOPE.md) for the full M0 functional scope, backlog, and financial assumptions.

---

## Financial Scope

```text
2 Instruments (LVMH, TotalEnergies)
+
1 Benchmark (CAC 40)
+
1 Provider (Yahoo Finance via yfinance)
+
1-Year Daily Window (Common Dates)
+
Comparative Performance & Interactive Dash UI
```

| Role | Asset | Yahoo Ticker | Exchange |
| :--- | :--- | :--- | :--- |
| **Benchmark** | CAC 40 | `^FCHI` | Euronext Paris |
| **Instrument A** | LVMH Moët Hennessy Louis Vuitton | `MC.PA` | Euronext Paris |
| **Instrument B** | TotalEnergies SE | `TTE.PA` | Euronext Paris |

**Central Business Question:**
> How do **LVMH** and **TotalEnergies** perform relative to the **CAC 40** benchmark over the same 1-year daily period?

---

## Analytical Contract

All three series are normalized to canonical rows (`date`, `ticker`, `open`, `high`, `low`, `close`, `volume`), aligned on **common trading dates**, and evaluated using:
* **Period Return (%):** $(P_{\text{last}} / P_{\text{first}} - 1) \times 100$
* **Base-100 Normalization:** $B_t = 100 \times (P_t / P_0)$ for scale-independent visual comparison
* **Relative Performance (pp):** $R_{\text{instrument}} - R_{\text{benchmark}}$ for both LVMH and TotalEnergies vs. CAC 40

---

## Repository Structure & Architecture

```text
Python-Git-Linux-Final-Project-g07-tSHA/
├── .github/
│   └── workflows/          # CI (ruff lint + pytest) & SemVer release workflows
├── docs/
│   └── PROJECT_SCOPE.md    # M0 specifications, universe justification & backlog
├── scripts/                # Helper & versioning scripts (e.g., next_version.sh)
├── src/
│   ├── data/               # Yahoo Finance acquisition, normalization & offline fixtures
│   ├── analytics/          # Provider-neutral 3-series alignment, Base-100 & returns
│   └── app/                # Snapshot orchestration & interactive Dash dashboard
├── tests/                  # Deterministic pytest suite (offline fixtures only)
├── .gitignore
├── pyproject.toml          # Ruff & pytest configuration
├── requirements.txt        # Direct Python dependencies
└── README.md
```

**Design Principle:**
```text
Acquire once (3 series) -> Normalize once -> Align & calculate once -> Present in Dash
```

---

## Installation & Execution (Linux / Codespaces)

Clone the repository and set up a clean Python 3.12 virtual environment:

```bash
git clone <repository-url>
cd Python-Git-Linux-Final-Project-g07-tSHA

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Run the Application

```bash
# Launch the interactive Dash dashboard
python -m src.app.dashboard
```

*(Update the command above if your entrypoint is `python src/app/dashboard.py` or `python src/main.py`.)*

### Run Quality Checks & Tests

```bash
ruff check .
ruff format --check .
pytest -q
```

---

## Data Sources, Offline Mode & Known Limits

* **Live Market Data:** Retrieved from **Yahoo Finance** via `yfinance` (`period="1y"`, `interval="1d"`). No API keys or private credentials are required.
* **Offline Test Fixtures:** Automated tests in `tests/` run strictly on deterministic local sample data so CI remains fast and reproducible without external network calls. Sample data is never presented as `LIVE`.
* **Known Limits:** Yahoo Finance is an unofficial community data source and may occasionally experience rate limiting or temporary outages; the dashboard displays explicit error messages if data is unavailable or incomplete.
* **Exclusions:** Bloomberg (`blpapi`) and `AAPL` are excluded from this final project.

---

## Team Git & CI Workflow

All changes follow a traceable collaborative workflow:

```text
GitHub Issue -> feature branch -> commits -> Pull Request -> peer review -> CI green -> merge to main
```

* The developer assigned to an Issue/PR and the reviewer approving the PR are always **two distinct team members**.
* Pull Requests must pass `ruff check .`, `ruff format --check .`, and `pytest -q` before merging into `main`.
