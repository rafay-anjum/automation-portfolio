# AI-Based Investment Advisory & Portfolio Optimization System




## What It Does

An AI system that helps investors allocate capital across Pakistan Stock Exchange (PSX) stocks based on their personal financial profile. It scores stocks using a six-factor heuristic, filters by the investor's constraints, optimizes portfolio weights using local search algorithms, and explains every recommendation.

The system does **not** do real-time trading, price prediction, or deep learning. The focus is intelligent recommendation + portfolio optimization.

---

## How to Run

```bash
pip install streamlit pandas plotly
streamlit run app.py
```

---

## Project Files

| File | Purpose |
|---|---|
| `app.py` | Main Streamlit app — all four weekly deliverables as interactive pages |
| `heuristic.py` | Six-factor stock scoring engine with risk-adjusted weight profiles |
| `article_logic.py` | Propositional logic layer — processes PSX news articles into sentiment scores |
| `article_propositions.csv` | Structured propositions extracted from 120 PSX news articles |
| `article_summary.csv` | Per-stock sentiment summary |
| `psx_stock_profiles.csv` | Fundamental data for 10 selected PSX stocks |
| `psx_10_stocks.csv` | Historical price data for the 10 selected stocks |
| `psx_sector_sorted.csv` | Sector-sorted stock data |
| `formulas.txt` | Heuristic formula reference |

---

## How It Works

**Heuristic Scoring (6 factors)**

| Factor | Default Weight | Direction |
|---|---|---|
| Long-term CAGR (growth) | 27% | Higher = better |
| Annual volatility | 18% | Lower = better |
| Dividend yield | 13% | Higher = better |
| Sector diversification bonus | 18% | Higher = better |
| 3-month momentum | 14% | Higher = better |
| Article sentiment (news) | 10% | Higher = better |

Weights are dynamically rebalanced based on investor risk appetite (Low / Medium / High) and income preference.

**Optimization Algorithms**

- **Hill Climbing** — iteratively adjusts portfolio weights to improve the heuristic score, subject to constraints (weights sum to 1, no single stock > 40%, portfolio risk ≤ tolerance).
- **Simulated Annealing** — same objective with probabilistic acceptance of worse solutions to escape local optima.

**News Propositional Logic**

120 PSX news articles were processed into structured propositions (e.g., `revenue_growth(OGDC) ∧ ¬debt_concern(OGDC) → bullish(OGDC)`). The truth value of these propositions is aggregated into a per-stock sentiment score fed into the heuristic.
