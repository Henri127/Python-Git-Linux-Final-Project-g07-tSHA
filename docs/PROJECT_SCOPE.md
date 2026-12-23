# Project Scope — MarketPulse Final Project

> **Document:** `docs/PROJECT_SCOPE.md`  
> **Repository:** `Python-Git-Linux-Final-Project-g07-tSHA`  
> **Milestone:** M0 — Initial Specifications (to be completed before feature development)

---

## 1. Team, Governance & Validation

| Field | Value |
| :--- | :--- |
| **Group & Team** | Group `g07` — Team `tSHA` |
| **GitHub Repository** | `Python-Git-Linux-Final-Project-g07-tSHA` |
| **Team Referent** | `Henri` |
| **Instructor** | `Lionel` |
| **Universe Validation Status** | **Validated** by instructor (CAC 40, LVMH, TotalEnergies) |
| **Validation Date** | `2026-12-21` |

### Team Members & Roles

| Member | GitHub Handle | Primary Role(s) |
| :--- | :--- | :--- |
| `[Member 1 Name]` | `Henri` | Team Referent |
| `[Member 1 Name]` | `Adrien` | Data Layer (`src/data/`) |
| `[Member 2 Name]` | `Henri` | Analytics (`src/analytics/`) |
| `[Member 2 Name]` | `Adrien` | Unit Tests (`tests/`) |
| `[Member 3 Name]` | `Sharujan` | Dash Application & UX (`src/app/`) |
| `[Member 4 Name]` | `All` | CI/CD, Scripts & Documentation (`.github/workflows/`, `scripts/`) |

> **Collaboration Rule:** Every task follows `Issue -> branch -> Pull Request -> peer review -> merge`. The PR assignee (developer) and the PR reviewer must always be two different team members.

---

## 2. Financial Question & Target Audience

* **Financial Question:**  
  *How have two flagship French blue-chip equities from contrasting sectors—**LVMH** (Consumer Discretionary / Luxury) and **TotalEnergies** (Energy)—performed relative to the **CAC 40** benchmark index over a 1-year daily horizon?*
* **Why This Comparison?**  
  Comparing **LVMH** and **TotalEnergies** against the **CAC 40** contrasts two major heavyweight components of the Paris market that respond to different macroeconomic drivers (global luxury demand vs. energy/commodity cycles) against the broad French equity index.
* **Target Audience:**  
  Portfolio analysts, finance students, and instructors evaluating comparative equity performance, normalized growth, and excess return vs. a domestic benchmark.

---

## 3. Financial Universe & Data Sources

All three series are retrieved via **Yahoo Finance** (`yfinance`). **Bloomberg** and **AAPL** are explicitly excluded.

| Role | Name | Yahoo Ticker | Exchange | Justification & Link to Benchmark |
| :--- | :--- | :--- | :--- | :--- |
| **Benchmark** | CAC 40 | `^FCHI` | Euronext Paris | Flagship French large-cap equity index (40 largest stocks on Euronext Paris). |
| **Instrument A** | LVMH Moët Hennessy Louis Vuitton | `MC.PA` | Euronext Paris | Major CAC 40 constituent representing the global luxury & consumer discretionary sector. |
| **Instrument B** | TotalEnergies SE | `TTE.PA` | Euronext Paris | Major CAC 40 constituent representing the global energy & commodities sector. |

* **Data Source:** Yahoo Finance (`yfinance` Python library).
* **Offline Test Fixtures:** Deterministic local sample datasets stored in `data/sample/` (or `tests/fixtures/`) for automated `pytest` runs and offline verification. Sample fixtures are clearly labeled as offline/sample data and **never** presented as `LIVE` data.

---

## 4. Data Scope, Adjustments & Missing-Date Rules

| Parameter | Specification |
| :--- | :--- |
| **Target Lookback Period** | **1 Year** (`period="1y"`) — identical start/end window across all 3 series |
| **Frequency / Interval** | **Daily** (`interval="1d"`) |
| **Canonical Row Schema** | `date`, `ticker`, `open`, `high`, `low`, `close`, `volume` |
| **Price Field & Adjustment** | Daily `close` price (using Yahoo Finance adjusted/standard close consistently across all 3 series; `float` type enforced during normalization) |
| **Non-Trading & Missing Dates** | Euronext Paris holidays and weekends are naturally absent from trading data. Any remaining date mismatches across the 3 series are handled via **common-date inner alignment** (`align_series`), keeping only dates present in all 3 series so returns and spreads are computed on identical trading days. |
| **Missing / Invalid Values** | Rows with missing (`NaN`) or non-numeric `close` values are filtered or raise an explicit validation error before analytics. |

---

## 5. Planned KPIs, Charts & Dash Interface

### Core Analytical Metrics (`src/analytics/`)
All metrics are computed on the **3 aligned series** (`MC.PA`, `TTE.PA`, `^FCHI`):
1. **Period Return (%):** $(P_{\text{last}} / P_{\text{first}} - 1) \times 100$ for Instrument A, Instrument B, and Benchmark.
2. **Cumulative Performance / Base-100 Series:** $B_t = 100 \times (P_t / P_0)$ so all three series start at `100.0` on the first common date, neutralizing scale differences (e.g., index points vs. share price in EUR).
3. **Relative Performance / Spread vs. Benchmark (pp):**  
   * $\text{Spread}_{\text{LVMH}} = R_{\text{LVMH}} - R_{\text{CAC 40}}$ (in percentage points)  
   * $\text{Spread}_{\text{TotalEnergies}} = R_{\text{TotalEnergies}} - R_{\text{CAC 40}}$ (in percentage points)

### Dash Dashboard Layout (`src/app/`)
* **Header & Metadata Banner:** Project title, selected benchmark (`CAC 40`), both instruments (`LVMH`, `TotalEnergies`), active period, frequency (`Daily`), currency/units (`EUR` / `pts` / `%` / `pp`), and data source status (`LIVE` vs. `OFFLINE_SAMPLE`).
* **KPI Summary Cards (3 + Spreads):**
  * CAC 40 Period Return (%)
  * LVMH Period Return (%) & Spread vs. CAC 40 (pp)
  * TotalEnergies Period Return (%) & Spread vs. CAC 40 (pp)
* **Main Comparative Chart:** Interactive Plotly line chart plotting all **3 Base-100 curves** (or cumulative return curves) on the same timeline.
* **Interactive Controls (Minimum):**
  * **Metric Selector** (e.g., `Base-100` vs. `Cumulative Return (%)`) and/or **Lookback Sub-Period Selector** (e.g., `1M`, `3M`, `6M`, `1Y`) updating the chart and KPIs via Dash callbacks.
* **Error Handling:** Explicit, user-friendly error banner/message in the Dash UI if Yahoo Finance is unreachable or returns incomplete/empty data.

---

## 6. Backlog & Milestone Plan

> Link each row to the corresponding GitHub Issue once created in `Python-Git-Linux-Final-Project-g07-tSHA`.

| Issue | Milestone | Task Description | Acceptance Criteria | Assignee | Reviewer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `#1` | M0 | Write `docs/PROJECT_SCOPE.md` & validate universe | Scope doc merged via PR; CAC 40, LVMH, TTE validated | `Henri` | `no one, the reviewer system appeared later` |
| `#2` | M1 | Initialize repo structure, `README.md`, `requirements.txt`, `.gitignore` | Clean clone installs dependencies; folder layout matches spec | `Henri` | `no one, the reviewer system appeared later` |
| `#3` | M2 | Implement 3-series Yahoo Finance provider & offline fixtures (`src/data/`) | Fetches & normalizes `^FCHI`, `MC.PA`, `TTE.PA` (1Y daily); offline sample ready | `Adrien` | `Henri` |
| `#4` | M2 | Upgrade analytics for 3-series alignment, Base-100, returns & spreads (`src/analytics/`) | Provider-neutral functions; aligns 3 series on common dates | `Henri ` | `Sharujan and Adrien` |
| `#5` | M3 | Build 3-series Dash dashboard with KPIs, interactive control & error states (`src/app/`) | Plots 3 curves, shows KPIs + spreads, handles missing data cleanly | `Sharujan` | `Adrien and Henri` |
| `#6` | M4 | Write deterministic unit tests (`tests/`) & GitHub Actions CI/CD (`.github/workflows/`) | `ruff check .`, `ruff format --check .`, `pytest -q` pass on local fixtures; SemVer release workflow | `Adrien` | `Henri` |
| `#7` | M4/M5 | Final README verification, clean-clone test & defense evidence | Fresh clone runs with zero secrets; all members ready for defense | `All` | `All` |

---

## 7. Launch, Testing, Risks & Exclusions

### Launch & Test Commands (Linux / Codespaces)
```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
python -m pip install -r requirements.txt

# 3. Run code quality & deterministic tests
ruff check .
ruff format --check .
pytest -q

# 4. Run terminal summary & Dash dashboard
python -m src.app.dashboard   # (or python src/app/dashboard.py, per repo entrypoint)
```

### Risks & External Dependencies
* **Yahoo Finance Availability:** `yfinance` is a community library and can experience rate limits or temporary outages. *Mitigation:* Explicit error handling in the app + deterministic offline fixtures for CI and `pytest`.
* **Calendar Mismatches:** Cross-checking dates across all 3 series ensures no division-by-zero or misaligned date comparisons.

### Explicit Exclusions
* **No Bloomberg integration** (`blpapi` / `bloomberg_provider.py` removed per instructor guidance).
* **No `AAPL`** as a final project instrument.
* **No Docker, Kubernetes, or cloud deployment** required.
* **No live network calls in CI (`pytest`)** — all CI tests run strictly on local deterministic fixtures.
