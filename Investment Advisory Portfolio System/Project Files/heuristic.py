import pandas as pd

# ── Default weights (must sum to 100) ────────────────────────────────────────
# Six factors: the original five plus ARTICLE_SENTIMENT (news/propositional
# logic score derived from 120 PSX articles — see article_logic.py).
# Weights were redistributed proportionally from the original 5-factor design
# (30/20/15/20/15) to accommodate the new 10-point article_sentiment weight.
DEFAULT_WEIGHTS = {
    'growth':           27,   # was 30 — long-term CAGR (higher = better)
    'volatility':       18,   # was 20 — annual volatility (lower = better)
    'dividend':         13,   # was 15 — dividend yield (higher = better)
    'sector_div':       18,   # was 20 — sector diversification bonus
    'momentum':         14,   # was 15 — 3-month price momentum
    'article_sentiment': 10,  # NEW  — news article propositional logic score
}


def get_weights(risk_appetite='Medium', income_preference=False, duration_years=5):
    w = DEFAULT_WEIGHTS.copy()

    if risk_appetite == 'Low':
        w['volatility']        = 30   # safety-first: heavier penalty for price swings
        w['growth']            = 12
        w['dividend']          = 18   # income matters more for conservative investors
        w['momentum']          =  8
        w['sector_div']        = 18
        w['article_sentiment'] = 14   # news sentiment is a leading risk indicator
    elif risk_appetite == 'High':
        w['growth']            = 40   # maximise capital appreciation
        w['volatility']        =  8
        w['momentum']          = 18
        w['dividend']          =  5
        w['sector_div']        = 18
        w['article_sentiment'] = 11

    if income_preference:
        w['dividend']          = w['dividend'] + 12
        w['growth']            = max(w['growth']   - 8, 5)
        w['momentum']          = max(w['momentum'] - 4, 5)

    if duration_years <= 2:
        w['momentum']          = w['momentum'] + 8
        w['growth']            = max(w['growth'] - 8, 5)
    elif duration_years >= 8:
        w['growth']            = w['growth'] + 8
        w['momentum']          = max(w['momentum'] - 8, 5)

    total = sum(w.values())
    return {k: round(v / total * 100, 1) for k, v in w.items()}


def _minmax(series, invert=False):
    mn, mx = series.min(), series.max()
    if mx == mn:
        return pd.Series([0.5] * len(series), index=series.index)
    norm = (series - mn) / (mx - mn)
    return (1 - norm) if invert else norm


def score_stocks(df_profiles, risk_appetite='Medium', income_preference=False,
                 duration_years=5, excluded_sectors=None, preferred_sectors=None):
    excluded_sectors  = excluded_sectors  or []
    preferred_sectors = preferred_sectors or []
    df = df_profiles.copy()

    if excluded_sectors:
        df = df[~df['SECTOR'].isin(excluded_sectors)].copy()
    if df.empty:
        return df

    # ── Normalise the original five quantitative factors ───────────────────
    df['_norm_growth']   = _minmax(df['HISTORICAL_GROWTH_CAGR_%'])
    df['_norm_vol']      = _minmax(df['VOLATILITY_ANNUAL_%'], invert=True)
    df['_norm_div']      = _minmax(df['DIVIDEND_YIELD_%'])
    df['_norm_momentum'] = _minmax(df['MOMENTUM_TREND_%'])

    if preferred_sectors:
        df['_norm_sector'] = df['SECTOR'].apply(
            lambda s: 1.0 if s in preferred_sectors else 0.5
        )
    else:
        df['_norm_sector'] = 1.0

    # ── Normalise the new article-sentiment factor (0–100 → 0–1) ──────────
    # ARTICLE_SENTIMENT_SCORE is already on a 0–100 scale; we normalise it
    # with min-max so it sits on the same 0–1 range as the other factors.
    if 'ARTICLE_SENTIMENT_SCORE' in df.columns:
        sentiment_col = pd.to_numeric(df['ARTICLE_SENTIMENT_SCORE'], errors='coerce').fillna(50)
        df['_norm_sentiment'] = _minmax(sentiment_col)
    else:
        # Fallback: neutral score if column is absent
        df['_norm_sentiment'] = 0.5

    w = get_weights(risk_appetite, income_preference, duration_years)

    df['HEURISTIC_SCORE'] = (
        df['_norm_growth']    * w['growth']            / 100 * 100 +
        df['_norm_vol']       * w['volatility']        / 100 * 100 +
        df['_norm_div']       * w['dividend']          / 100 * 100 +
        df['_norm_sector']    * w['sector_div']        / 100 * 100 +
        df['_norm_momentum']  * w['momentum']          / 100 * 100 +
        df['_norm_sentiment'] * w['article_sentiment'] / 100 * 100
    ).round(2)

    df['WHY_SELECTED'] = df.apply(lambda row: _explain(row, df), axis=1)
    df = df.drop(columns=[c for c in df.columns if c.startswith('_')])
    return df.sort_values('HEURISTIC_SCORE', ascending=False).reset_index(drop=True)


def _explain(row, df):
    reasons = []
    if row['HISTORICAL_GROWTH_CAGR_%'] >= df['HISTORICAL_GROWTH_CAGR_%'].quantile(0.66):
        reasons.append(f"Strong CAGR ({row['HISTORICAL_GROWTH_CAGR_%']}%)")
    if row['VOLATILITY_ANNUAL_%'] <= df['VOLATILITY_ANNUAL_%'].quantile(0.33):
        reasons.append(f"Low volatility ({row['VOLATILITY_ANNUAL_%']}%)")
    if row['DIVIDEND_YIELD_%'] >= df['DIVIDEND_YIELD_%'].quantile(0.66):
        reasons.append(f"High dividend yield ({row['DIVIDEND_YIELD_%']}%)")
    if row['STABILITY_SCORE'] >= 60:
        reasons.append(f"High stability ({row['STABILITY_SCORE']})")
    if row['MOMENTUM_TREND_%'] > 10:
        reasons.append(f"Positive momentum (+{row['MOMENTUM_TREND_%']}%)")
    if 'ARTICLE_SENTIMENT_SCORE' in row and pd.notna(row['ARTICLE_SENTIMENT_SCORE']):
        score = float(row['ARTICLE_SENTIMENT_SCORE'])
        if score >= 80:
            reasons.append(f"Strong news sentiment ({score:.0f}/100)")
        elif score < 55:
            reasons.append(f"Weak news sentiment ({score:.0f}/100)")
    if 'ARTICLE_RECOMMENDATION' in row and row['ARTICLE_RECOMMENDATION'] == 'NOT_RECOMMENDED':
        reasons.append("⚠ Article analysis: NOT recommended")
    if not reasons:
        reasons.append("Sector diversification benefit")
    return "; ".join(reasons)
