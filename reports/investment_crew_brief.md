# Investment_Model_ML — Crew Briefing (2026-12-08)

## 1. Portfolio Briefing
**PORTFOLIO BRIEFING: Investment_Model_ML**  
**Date:** 2026-12-08  
**Prepared by:** Reporting & Portfolio Briefing Specialist  
**Status:** **RED — DO NOT ALLOCATE LIVE CAPITAL**

---

### The Bottom Line in One Sentence

The model is not ready for live trading. It shows only a marginal edge, uses rigid risk rules that ignore market volatility, is blind to major economic drivers, and lacks the mandatory performance metrics required to approve any capital allocation.

---

### Key Takeaways

1. **The edge is unproven.**  
   The model’s validation score is 0.574—barely better than a coin flip. With fixed profit targets of 1.0%–1.5% and a fixed 1.5% stop-loss, the risk/reward is roughly 1:1. After trading costs, the model would need to win well over half its trades just to break even, and there is no evidence it can do that consistently.

2. **The risk rules are too rigid.**  
   Profit targets and stop-losses are fixed percentages, not adjusted for market volatility. In quiet markets, stops get hit by normal noise; in turbulent markets, targets are too small to justify the risk.

3. **The model is blind to the macro economy.**  
   It only looks at stock prices and SPY’s trend line. It does not account for interest rates, inflation, credit conditions, the U.S. dollar, or market breadth—factors that heavily influence low-beta “defensive” stocks.

4. **The training data is outdated.**  
   The model learns from a 10-year window that includes the ultra-low-interest-rate era of 2020–2021. Those patterns may not apply to today’s higher-rate environment.

5. **Mandatory metrics are missing.**  
   The system cannot currently show win rate, net profit per trade after costs, or maximum drawdown—the three hard gates required before any model can be promoted to live trading.

6. **Human oversight is incomplete.**  
   The current rules require a human sign-off at the 7-day mark, but it is unclear whether humans must approve stop-losses, early exits, or holding beyond seven days.

---

### Current Risk Status

| Area | Status | Why |
|------|--------|-----|
| **Live Trading** | **PROHIBITED** | No live capital should be allocated until the model is rebuilt and validated. |
| **Model Promotion** | **REJECTED** | The challenger model fails to meet promotion gates; key metrics are absent. |
| **Payoff Structure** | **CRITICAL RISK** | Fixed 1:1 risk/reward with a coin-flip model is likely to lose money after costs. |
| **Volatility Controls** | **CRITICAL RISK** | No volatility-based stops or targets; exits do not adapt to market conditions. |
| **Regime Logic** | **HIGH RISK** | SPY above its 200-day line does not mean low-beta stocks are safe; credit, rates, and breadth are ignored. |
| **Human Approval** | **HIGH RISK** | Approval workflow is ambiguous for stop-losses, early exits, and holds beyond seven days. |
| **Data & Features** | **MEDIUM–HIGH RISK** | No macro data source, no ATR volatility measure, and potential look-ahead bias in macro data. |

---

### Pending Human Approvals

Before any code change, backtest, or simulated trade moves forward, the following sign-offs are required:

1. **Pre-Entry Regime Sign-Off** — A human must approve the market regime using both price (SPY vs. 200-day SMA) **and** macro factors (rates, inflation, credit spreads, dollar strength, breadth). Price-only classification is not enough.
2. **Entry Probability Override** — Even when the model clears its 0.56 probability threshold, a human must independently confirm the setup because the model’s predictions are not yet reliable.
3. **Stop-Loss Execution** — Manual human approval is recommended for any stop-loss trigger until an automated stop protocol is documented, backtested, and signed off by the risk committee.
4. **7-Day Sell Review** — Human approval is required before selling at day 7, and also required to hold any position beyond seven days. No automatic extensions.
5. **Limit Breaches** — Any breach of position limits (12% max weight, 8 positions max, 8% max drawdown) triggers an immediate trading halt pending written risk-committee approval to resume.
6. **Model Promotion** — The Managing Director must approve any move from challenger to champion. This requires proof of win rate, net expectancy after costs, and drawdown—all three clearing gates simultaneously in bull, neutral, and bear market tests.

---

### Next Steps & Action Plan

**Immediate (by 2026-12-09)**
- **Suspend all live order routing.** Paper-trade only.
- **Verify live macro data** as of 2026-12-08: Fed funds rate, 10-year and 2-year Treasury yields, CPI/PCE inflation, unemployment, VIX, U.S. Dollar Index, and credit spreads.
- **Classify the current regime** using both price and macro context; document any divergence between the two.

**Short Term (by 2026-12-12)**
- **Add volatility measures:** Introduce 20-day Average True Range (ATR) so targets and stops can scale with market volatility instead of using fixed percentages.
- **Add macro features:** Feed the model interest rates, inflation, VIX, credit spreads, and dollar strength with strict “as-of” date rules to prevent using future data.
- **Retrain and measure:** Check if the validation score improves meaningfully above 0.574.

**Medium Term (by 2026-12-18)**
- **Shorten the training window:** Reduce the lookback from 10 years to 4–5 years, or weight recent years more heavily, so the model learns today’s rate regime, not the zero-rate era.
- **Run regime-specific backtests:** Show win rate, net expectancy after costs, and drawdown separately for bull, neutral, and bear markets.
- **Paper-trade for 2–3 weeks:** Confirm average daily profit is zero or better after estimated commissions and slippage.

**Before Any Live Capital Allocation**
- Produce a validation report with win rate, net expectancy per trade, and maximum drawdown.
- All three must clear the promotion gates simultaneously.
- The Managing Director must sign off on promotion, regime changes, and any position-size or leverage increases.

---

### What We Are Not Doing

- We are **not** allocating live capital to this model.
- We are **not** promoting the challenger model to champion status.
- We are **not** allowing unsupervised automatic stop-losses or 48-hour forced exits without human review.
- We are **not** entering trades based on price-only regime signals without macro confirmation.

---

### Owners & Deadlines Summary

| Action | Owner | Deadline |
|--------|-------|----------|
| Verify live macro figures | Data Engineer | 2026-12-09 EOD |
| Classify regime (price + macro) | Quant Analyst | 2026-12-09 EOD |
| VIX vs. target-hit diagnostic | Back-test Engineer | 2026-12-10 EOD |
| Add macro features & retrain | ML Engineer | 2026-12-12 EOD |
| Volatility-scaled targets/stops + paper trade | Quant Engineer | 2026-12-15 EOD |
| Shorten lookback & retrain | ML Engineer | 2026-12-15 EOD |
| Regime-stratified backtests | Quant Analyst | 2026-12-18 EOD |
| Final promotion decision | Managing Director | After all above are complete |

## 2. Updated Economic Principles
**Economics & Market Regime Brief — Project: Investment_Model_ML**  
**Date:** 2026-12-08  
**Role:** Economics & Market Regime Researcher  
**Status:** All macro figures below are marked **[Verify]** because I do not have live access to 2026 data. Treat them as placeholders to confirm before changing code or capital allocation.

---

## 1. Macro Scan Framework (Confirm Before Trading)

Before recalibrating the model, pull the following live figures as of 2026-12-08:

| Variable | Why It Matters | Verification Label |
|----------|---------------|-------------------|
| Federal Reserve policy rate / target range | Determines the discount rate applied to defensive “bond-proxy” stocks | [Verify: Fed funds rate as of 2026-12-08] |
| 10-year Treasury yield & 2-year yield | Drives yield-curve shape and rate sensitivity of staples/utilities | [Verify: UST 10Y and 2Y yields] |
| Headline & core CPI / PCE (YoY) | Determines whether inflation is sticky or disinflating | [Verify: latest inflation print] |
| Unemployment rate & payroll trend | Signals labor-market tightness and recession risk | [Verify: latest employment data] |
| VIX level and term structure | Gauges expected volatility; affects whether 1–1.5% targets are reachable | [Verify: VIX spot and 1M/3M futures] |
| U.S. Dollar Index (DXY) | Affects multinational earnings for large-cap names in the watchlist | [Verify: DXY level] |
| Credit spreads (IG / HY OAS) | Indicates financial conditions; SPY can be bullish while credit is tightening | [Verify: spread levels] |

---

## 2. How Rates, Inflation, and Trends Affect This Strategy

### Low-Beta Large-Caps (PG, KO, WMT, JNJ, utilities, etc.)
These names often behave like **bond proxies**. If **[Verify: 10-year Treasury yields]** are elevated or rising, their valuations can compress even when earnings are stable. If inflation is sticky ([Verify: core CPI/PCE]), consumer staples may face margin pressure; if growth is slowing, their defensive qualities may reassert.

**Key risk:** A low-beta stock is not automatically “safe” in a high-rate or volatile regime. It can still fall when the sector rotates out of defensives or when rate-sensitive utilities sell off.

### SPY Regime Classification
The current regime logic relies on SPY vs. its 200-day SMA plus a 60-day momentum threshold. That is **price-only**. In 2026, SPY could be in a “bull” regime by that definition while:
- Breadth is narrow (only mega-cap tech is rising),
- Credit spreads are widening,
- The dollar is surging, or
- Real rates are climbing fast.

In that environment, the average low-beta name in your watchlist may be neutral or bearish even though `market_regime_id = 2` (bull). This creates **regime misclassification risk**—the model thinks conditions are favorable when the underlying low-beta universe is not participating.

### Fast Turnover (1–1.5% in 48 Hours)
This assumes enough daily volatility to hit a small profit target quickly. If **[Verify: VIX]** is very low (compressed volatility), a 1.25% two-day move may be statistically rare, which helps explain the weak validation metrics below.

---

## 3. Outdated Assumptions in the Current Config

| File | Current Assumption | Why It May Be Outdated |
|------|-------------------|------------------------|
| `ml_pipeline/config.py` | `LOOKBACK_YEARS = 10` | A 10-year window likely includes the 2020–2021 zero-rate era. If 2026 is a higher-rate regime, those patterns may be misleading noise. |
| `ml_pipeline/config.py` | Regime based only on `spy_spread_200` (±2% from 200 SMA) | Ignores macro regime (rates, inflation, credit). SPY can be above its 200 SMA while financial conditions are tightening. |
| `strategy_config.py` | `allowed_entry_regimes = [1, 2]` (neutral & bull only) | Completely excludes bear regime. Oversold low-beta names can offer mean-reversion entries in bear markets; excluding them removes potential setups. |
| `strategy_config.py` | Fixed `target_profit_min/max` (1.0%–1.5%) and `stop_loss_pct` (1.5%) | Does not scale with volatility. In low-vol regimes the stop is too tight; in high-vol regimes the target is too small. |
| `ml_pipeline/config.py` | Feature set has zero macro variables | The model sees price, volume, and beta, but not whether the Fed is hiking, cutting, or holding steady. |
| `train_metrics.json` | `val_roc_auc: 0.574` | Barely better than a coin flip. The model is not yet producing a reliable edge for fast-turnover trading. |
| `strategy_config.py` | `min_entry_probability: 0.56` | With a 0.574 ROC-AUC model, this filter is likely admitting noise or rejecting everything. |

---

## 4. Recommended Parameter & Feature Updates (Plain English)

### A. Make Risk Parameters Adaptive, Not Fixed
1. **Replace fixed profit targets** with volatility-based targets.  
   *Example:* Use 1.0x to 1.5x of the stock’s 20-day Average True Range (ATR) instead of a hard 1.0%–1.5%. When volatility is low, targets shrink; when volatility is high, they expand.
2. **Make the stop-loss volatility-adjusted.**  
   *Example:* 1.5x or 2x of daily ATR instead of a flat 1.5%. This prevents getting stopped out by normal noise in quiet markets.
3. **Add a volatility filter.**  
   *Example:* Skip new entries if VIX is below a threshold (e.g., [Verify: VIX < 12]) because there may not be enough movement to hit a 48-hour target.

### B. Update Regime Logic
4. **Add macro context to regime labels.**  
   Instead of only SPY vs. 200 SMA, consider a composite regime that also checks:
   - Is the yield curve inverted or steepening? ([Verify: 10Y–2Y spread])
   - Are credit spreads widening? ([Verify: HY OAS])
   - Is the dollar strong? ([Verify: DXY trend])
5. **Reconsider the bear regime.**  
   Test whether low-beta mean-reversion setups work in regime 0 (bear) with smaller position sizes and tighter stops, rather than banning entries entirely.

### C. Add Macro Features to the ML Model
6. **Add these features** (all marked [Verify] for current values):
   - `fed_funds_rate` (current policy rate)
   - `cpi_yoy` or `pce_yoy` (inflation trend)
   - `treasury_10y` and `treasury_2y` (levels and spread)
   - `dxy` (dollar strength)
   - `vix` (expected volatility)
   - `hy_oas` or credit spread (financial conditions)
   - `spy_advance_decline_ratio` (market breadth—are most stocks rising or just a few?)
   - `days_since_earnings` (avoid earnings-gap risk on fast trades)
7. **Add interaction terms.**  
   Example: `beta_90d * market_regime_id` so the model learns that beta behaves differently in bull vs. bear markets.

### D. Fix the Training Window and Validation
8. **Shorten or reweight the lookback.**  
   Reduce `LOOKBACK_YEARS` from 10 to 4–5, or give more weight to recent years, so the model learns the current rate regime rather than the zero-rate era.
9. **Backtest by regime.**  
   Run separate walk-forward tests for bull, neutral, and bear markets. Do not assume one set of parameters works in all three.
10. **Raise the bar for promotion.**  
    With transaction costs on fast turnover, a challenger win rate of 0.52 and expectancy of +0.15% is likely too thin. Require a higher win rate and positive expectancy after estimated slippage and commissions before promoting a model to “champion.”

---

## 5. Immediate Next Steps

1. **[Verify]** Pull the live macro list in Section 1 as of 2026-12-08.
2. Classify the current regime using both price (SPY vs. 200 SMA) and macro (rates, inflation, credit).
3. Run a quick diagnostic: how often did the model hit its 1.25% target in 2 days during periods when [Verify: VIX] was below 15 vs. above 20?
4. Add 2–3 macro features (e.g., 10Y yield, VIX, credit spread) and retrain; check if validation ROC-AUC moves meaningfully above 0.574.
5. Paper-trade any parameter changes before live capital allocation.

---

**Bottom line in plain English:**  
The current model was built assuming low-beta stocks are automatically defensive and that a 1–1.5% two-day target is reliably reachable. In today’s environment—whatever the exact rates and inflation prints are [Verify]—low-beta names can still suffer when rates rise or when the market is led by only a few mega-cap stocks. The model’s weak validation score (0.574) means it is not yet trustworthy for real money. Before trading, add macro context, make profit targets and stops flexible with volatility, shorten the training window to match today’s rate regime, and prove the edge works separately in bull, neutral, and bear markets.

## 3. Managing Director Action Plan
**Managing Director – Quantitative Portfolio Lead**  
**Date:** 2026‑12‑08  
**Project:** Investment_Model_ML  

---

## 1. Situation in Plain English  

- **The model was built on a 10‑year history that includes the ultra‑low‑rate 2020‑2021 era.** That history no longer reflects today’s higher‑rate, higher‑inflation environment, so the patterns it learned are noisy.  
- **The regime classifier only looks at SPY vs. its 200‑day SMA.** That tells us whether the index is above a trend line, but it says nothing about the underlying financial conditions (rates, credit, dollar strength, volatility). In 2026 the market could be “bull” by that rule while credit is tightening, the dollar is soaring, and low‑beta defensive stocks are under pressure.  
- **Profit targets and stop‑losses are fixed percentages (1.0‑1.5% target, 1.5% stop).** In a low‑volatility world the stop is too tight (you get stopped out by normal noise) and the target is too small to be worth the effort. In a high‑volatility world the target is too modest to compensate for the risk.  
- **The model’s validation score is only 0.574 ROC‑AUC** – barely better than a coin flip. With transaction costs on a 48‑hour turnover, the expected edge is negative.  
- **We have not tested the strategy inside each market regime (bull, neutral, bear).** A model that works in a bull market may lose money in a bear market, and vice‑versa.  

**Bottom line:** The current configuration is outdated, the risk controls are rigid, and the edge is unproven. Before we allocate any capital we must:

1. **Verify the live macro data** (rates, yields, inflation, credit, VIX, DXY).  
2. **Add macro context to the regime logic.**  
3. **Make profit targets and stops volatility‑adjusted.**  
4. **Enrich the feature set with macro variables.**  
5. **Shorten/re‑weight the look‑back window to focus on the current rate regime.**  
6. **Run separate back‑tests for each regime and require a higher win‑rate / positive expectancy before promoting a model.**  

---

## 2. Immediate Next Steps (What we need to do first)

| # | Action | Owner (Specialist) | Deadline | Success Metric |
|---|--------|--------------------|----------|----------------|
| 1 | Pull live macro figures (Fed funds rate, 10Y & 2Y yields, CPI/PCE YoY, unemployment, VIX spot & futures, DXY, IG/HY OAS spreads) as of 2026‑12‑08. | **Data Engineer** (Live‑feed integration) | 2026‑12‑09 EOD | All fields marked **[Verify]** filled with real numbers. |
| 2 | Classify the current market regime using **both** price‑only (SPY vs. 200‑day SMA) **and** macro (yield curve, credit spreads, dollar trend, VIX). | **Quant Analyst** | 2026‑12‑09 EOD | Regime label(s) recorded; note any divergence between price‑only and macro‑adjusted classification. |
| 3 | Run a quick diagnostic: count how many times the model hit the 1.25 % two‑day target when **VIX < 15** vs. **VIX ≥ 15**. | **Back‑test Engineer** | 2026‑12‑10 EOD | Report showing hit‑rate difference; confirm that low‑vol periods are indeed rare. |
| 4 | Add **three** macro features to the ML pipeline (e.g., `fed_funds_rate`, `cpi_yoy`, `treasury_10y`). Retrain and check if validation ROC‑AUC improves >0.01. | **ML Engineer** | 2026‑12‑12 EOD | ROC‑AUC ≥ 0.585 (still modest but moving in the right direction). |
| 5 | Implement volatility‑scaled profit target & stop‑loss (use 1‑2 × 20‑day ATR). Run a paper‑trade simulation for 2 weeks. | **Quant Engineer** | 2026‑12‑15 EOD | Average daily P&L ≥ 0 after accounting for estimated commissions/slippage. |
| 6 | Reduce `LOOKBACK_YEARS` from 10 to 5 (or apply a weighting factor that gives more weight to the last 2‑3 years). Retrain and re‑evaluate validation metrics. | **ML Engineer** | 2026‑12‑15 EOD | Validation ROC‑AUC ≥ 0.590 and positive expectancy after costs. |
| 7 | Conduct regime‑specific back‑tests (bull, neutral, bear) with the updated parameters. Summarize win‑rate, expectancy, and max drawdown for each. | **Quant Analyst** | 2026‑12‑18 EOD | All three regimes show a **positive expectancy** (≥ +0.10 % per trade) and **win‑rate ≥ 55 %** in at least two regimes. |

---

## 3. Delegation & Risk‑Gate Checks  

- **Data Engineer** must verify that the live feed is truly “live” (no stale timestamps) before any code change that uses these numbers.  
- **Quant Analyst** must ensure that the regime classification logic is updated **before** any model retraining that relies on the new macro features.  
- **ML Engineer** must enforce **look‑ahead bias rules**: any macro variable used must be available at the time of the signal (i.e., no future‑dated data).  
- **Back‑test Engineer** must apply **transaction‑cost modeling** (commission + slippage) to the 48‑hour turnover assumption; otherwise the 0.15 % expectancy looks optimistic.  
- **All specialists** must document any assumption they change (e.g., new volatility‑scaling factor) and provide a short justification.  

---

## 4. What Requires Human (MD) Approval  

| Item | Reason it Needs MD Sign‑off |
|------|----------------------------|
| **Final decision to promote a model to “champion”** (i.e., move from challenger to live capital) | The current validation score (0.574) and the thin margin after costs mean the edge is not yet proven. MD must set the threshold (e.g., win‑rate ≥ 58 % and expectancy ≥ +0.20 % after costs). |
| **Changing the allowed entry regimes** (e.g., adding regime 0 – bear) | This alters the strategy’s risk profile; MD must approve the added exposure. |
| **Any increase in position size or leverage** | Must be vetted against the updated risk gates (volatility‑adjusted stops, macro regime filters). |
| **Approval of the shortened look‑back window** | MD must confirm that the 5‑year window is sufficient to capture the current rate regime and that the model will not be over‑fitted to recent data. |

---

## 5. Plain‑English Action Plan  

1. **Get the real numbers.** Without verified macro data we cannot trust any of the following steps.  
2. **Redefine the regime.** Add yield‑curve, credit‑spread, dollar, and volatility checks so the model knows whether the market is truly “bull” or just looking bullish on price alone.  
3. **Make the strategy adapt to volatility.** Use ATR‑based targets and stops; this prevents getting stopped out in quiet markets and ensures the target is meaningful when markets are noisy.  
4. **Feed the model the macro context it missed.** A few key variables (rates, inflation, credit, dollar, VIX, breadth) will let the model learn that a low‑beta stock may be risky when rates rise, even if the price chart looks fine.  
5. **Train on a more recent window.** The 10‑year history is dominated by zero‑rate conditions; a 5‑year window (or a weighted recent‑years approach) will teach the model the current environment.  
6. **Test separately in each market regime.** If the model only works in bull markets, we cannot trust it when the market turns. We need evidence that it survives bear and neutral conditions.  
7. **Raise the bar for promotion.** A 0.574 ROC‑AUC is not enough. After we add the above improvements, we will require a win‑rate of at least 55‑58 % and a positive expectancy (≥ +0.10 % per trade) after realistic transaction costs before we allow live trading.  

---

## 6. Summary for the Team  

- **Verify macro data first.** No code changes until we have real numbers.  
- **Add macro‑aware regime logic** and **volatility‑scaled risk controls**.  
- **Enrich the feature set** with the macro variables listed in Section 4.  
- **Shorten the training window** and **re‑train**; watch the validation ROC‑AUC.  
- **Run regime‑specific back‑tests** and only promote a model when it shows a clear edge in all relevant markets.  

Once the verification step is complete and the above updates are in place, reconvene for a brief review. I will then decide whether we have enough confidence to move a challenger model into live capital or if further iteration is required.  

**Let’s get the live macro numbers and start the verification.**

## 4. Data & Feature Report
**Data & Feature Engineering Review — Investment_Model_ML**  
**Date:** 2026-12-08  
**Role:** Data & Feature Engineering Specialist  
**Scope:** OHLCV pipelines, rolling stats, regime inputs, point-in-time integrity

---

## 1. Current State (from repo context only)

### Existing configuration
- **`src/ml_pipeline/config.py`** defines 15 price/volume/beta features in `FEATURE_COLUMNS`, a 2-day forward target (`target_rebound`) with a fixed 1.25% threshold, and a 10-year lookback (`LOOKBACK_YEARS = 10`).
- Regime logic is price-only: SPY vs. 200-day SMA with fixed ±2% bands, plus 60-day momentum and 252-day drawdown thresholds.
- Splits are chronological: 70% train / 15% validation / 15% test.
- **`config/strategy_config.py`** sets fixed profit targets (1.0%–1.5%), a fixed 1.5% stop-loss, and restricts entries to regimes 1 (neutral) and 2 (bull).
- **`models/candidate/train_metrics.json`** reports `val_roc_auc: 0.574374446434821`, `val_log_loss: 0.5515570106518629`, 24,316 train samples, 5,225 validation samples, and generic feature names `f_0` through `f_14`.

### What is NOT in repo context
- No macro data source (FRED, Alpha Vantage, etc.) or macro API keys are configured. **Not found in repo context.**
- No ATR (Average True Range) column exists in `FEATURE_COLUMNS` or config. **Not found in repo context.**
- No mapping between `f_0`…`f_14` in `train_metrics.json` and the named columns in `FEATURE_COLUMNS`. **Not found in repo context.**
- No sample-weighting or lookback-decay configuration; `LOOKBACK_YEARS` is a single integer. **Not found in repo context.**
- No point-in-time alignment rules for macro releases (CPI lag, FOMC announcement dates, earnings calendars). **Not found in repo context.**
- No data-quality schema for OHLCV (split/dividend adjustment, delisting, missing bars). **Not found in repo context.**

---

## 2. Feature Proposals Aligned to Economic Principles

All proposals below assume a **signal generated at or after the previous day’s close**. Any macro value used must be the latest value *known and published* on that date. No future-dated data.

### A. Volatility-scaled risk features (replace fixed targets/stops)
| Feature | Definition | Point-in-time rule |
|---------|------------|--------------------|
| `atr_20d` | 20-day Average True Range of the stock | Rolling close-to-close; no future leakage |
| `atr_pct_20d` | `atr_20d / close` | Same as above |
| `spy_atr_20d` | 20-day ATR of SPY | Same as above |

These support volatility-based profit targets and stops (e.g., 1.0×–1.5× ATR) instead of hard 1.0%–1.5% percentages.

### B. Macro features (all require external source)
| Feature | Definition | Point-in-time rule |
|---------|------------|--------------------|
| `fed_funds_rate` | Effective federal funds rate | Use last FOMC announcement in effect on signal date; forward-fill between meetings |
| `cpi_yoy` | Headline CPI year-over-year | Use the most recent CPI *released* on or before signal date (CPI for month t is usually released mid-month t+1; do not use unreleased current-month CPI) |
| `treasury_10y` | 10-year Treasury yield | Daily close on signal date (or previous close if signal is intraday) |
| `treasury_2y` | 2-year Treasury yield | Same as above |
| `treasury_10y_2y_spread` | `treasury_10y - treasury_2y` | Derived from same-day closes |
| `dxy` | U.S. Dollar Index close | Daily close |
| `vix` | VIX close | Daily close |
| `hy_oas` | High-yield option-adjusted spread | Latest available as of signal date; forward-fill if not daily |
| `spy_advance_decline_ratio` | SPY advancing issues / declining issues | Same-day or previous close; no future breadth data |

### C. Regime interaction terms
| Feature | Definition |
|---------|------------|
| `beta_90d_x_regime` | `beta_90d * market_regime_id` |
| `volatility_20d_x_regime` | `volatility_20d * market_regime_id` |

These let the model learn that beta and volatility behave differently in bull vs. bear vs. neutral regimes.

### D. Earnings safety feature
| Feature | Definition |
|---------|------------|
| `days_since_earnings` | Calendar days since last earnings announcement | Based on historical earnings dates only; no future earnings dates or EPS surprises |

---

## 3. Lookahead Bias Audit

| Risk | Source | Required Fix |
|------|--------|--------------|
| **CPI lookahead** | CPI for month *t* is released in month *t+1*. Using current-month CPI on a signal in month *t* leaks future information. | Align to release date, not data date. Use the most recent *published* CPI as of signal date. |
| **FOMC lookahead** | Rate changes happen at scheduled meetings. Using the new rate before the announcement leaks future policy. | Forward-fill the rate from the last completed FOMC meeting. |
| **Macro revisions** | CPI, GDP, and employment data are revised after initial release. Using latest revised values for historical dates leaks information not available at the time. | Use real-time vintage data where possible; otherwise document staleness and revision risk. |
| **Earnings surprise** | Actual EPS/revenue is unknown before the announcement. | Only use `days_since_earnings` or scheduled calendar dates; never include actual surprise values. |
| **Intraday vs. close** | If signals are generated intraday, using that day’s close for SPY or macro yields leaks the closing price. | Use previous close for same-day intraday signals, or explicitly timestamp signal generation after market close. |

---

## 4. Missing Data & Distortion Risks

1. **Macro data is not daily.** CPI is monthly, FOMC is roughly every six weeks, credit spreads may be weekly. Forward-filling creates stale values that do not reflect current conditions.  
   *Fix:* Add a `macro_staleness_days` column (days since last update) so the model can discount stale macro readings.

2. **OHLCV adjustments.** Splits and dividends must be adjusted before computing returns, SMAs, and ATR.  
   *Fix:* Confirm raw data is split/dividend-adjusted; add a validation check for zero or negative prices and volume.

3. **Symbol `BRK.B`** contains a period.  
   *Fix:* Ensure file naming, database keys, and API requests handle the ticker correctly.

4. **`train_metrics.json` uses `f_0`…`f_14`.** Without a mapping to `FEATURE_COLUMNS`, we cannot verify which features produced the 0.574 ROC-AUC.  
   *Fix:* Add a `feature_mapping.json` or update `train_metrics.json` with actual column names.

---

## 5. Data Gaps & Fixes Required Before Training (Plain English)

1. **Add a macro data source.** Configure an API key and endpoint (e.g., FRED) for Treasury yields, CPI, VIX, DXY, and credit spreads. None exists in the current config. **Not found in repo context.**

2. **Add ATR to the feature pipeline.** The current feature list has no volatility-range measure, so volatility-adjusted targets and stops cannot be computed. Add `atr_20d` and `atr_pct_20d`.

3. **Add macro features to `FEATURE_COLUMNS`.** The model currently sees only price, volume, and beta. Add at least `vix`, `treasury_10y`, `fed_funds_rate`, and `cpi_yoy` with strict as-of-date alignment.

4. **Add regime interaction terms.** Add `beta_90d_x_regime` so the model can learn regime-dependent behavior.

5. **Fix macro release-lag alignment.** Build a lookup table for CPI release dates and FOMC meeting dates so the pipeline never uses a macro value before it was publicly available.

6. **Shorten or reweight the lookback.** `LOOKBACK_YEARS = 10` includes the 2020–2021 zero-rate era. Either reduce to 4–5 years or add sample weights that emphasize recent years. No weighting scheme exists in config. **Not found in repo context.**

7. **Map `train_metrics.json` feature names.** Replace or supplement `f_0`…`f_14` with the actual column names so validation results are traceable to `FEATURE_COLUMNS`.

8. **Add OHLCV data-quality checks.** Validate adjusted close, splits, dividends, missing bars, and delisted symbols before feature computation.

9. **Add staleness flags for macro data.** Because macro series update at different frequencies, include a column showing how many days old each macro value is at signal time.

10. **Define point-in-time rules in code.** Document (and enforce) that all macro values are the latest *published* values as of the signal date, never future-dated or revised-with-hindsight values.

---

## 6. Bottom Line

The current feature set is purely technical and price-based, which matches the existing `FEATURE_COLUMNS` but leaves the model blind to the macro regime shifts described in the updated economic principles. Before retraining, the pipeline needs: (1) a configured macro data source, (2) ATR and macro features with strict as-of-date alignment, (3) regime interaction terms, (4) a shortened or reweighted lookback, and (5) a feature-name mapping for `train_metrics.json`. None of these are present in the repository context provided.

## 5. Model & Champion/Challenger Report
**Recommendation: HOLD — Do Not Promote Challenger to Champion**

---

### 1. What the Promotion Gates Require vs. What We Have

| Promotion Gate (from `strategy_config.py`) | Required | Available in `train_metrics.json` |
|--------------------------------------------|----------|-----------------------------------|
| Minimum challenger win rate                | ≥ 0.52   | **Not reported**                  |
| Minimum challenger expectancy (net)        | ≥ 0.0015 (+0.15%/trade) | **Not reported** |
| Maximum allowed drawdown                   | ≤ 0.08 (8%) | **Not reported** |

**Only validation metrics present:** `val_roc_auc = 0.574`, `val_log_loss = 0.552`.  
Win rate, expectancy, and drawdown — the three hard gates — are **absent**.

---

### 2. What the 0.574 ROC-AUC Tells Us (Plain English)

- A random coin flip scores 0.50. The candidate model scores **0.574** — a marginal edge at best.
- With a 1.0%–1.5% profit target and a 1.5% fixed stop-loss, the **payoff ratio is roughly 1:1**. To be profitable after slippage and commissions, you need a win rate **well above 55%**.
- The config’s `min_entry_probability = 0.56` assumes the model’s predicted probabilities are well-calibrated. At 0.574 ROC-AUC, they almost certainly are not.
- **Bottom line:** The model’s discrimination is too weak to reliably clear the 0.52 win-rate gate *after* transaction costs on fast-turnover trades.

---

### 3. Structural Deficiencies That Invalidate Any Promotion Decision Today

| Deficiency | Why It Blocks Promotion |
|------------|------------------------|
| **No win rate / expectancy / drawdown in validation output** | Cannot verify the three promotion gates. |
| **Feature names are `f_0`…`f_14`** | No traceability to `FEATURE_COLUMNS`; cannot audit what drove the 0.574. |
| **Zero macro features** (Fed rate, CPI, yields, VIX, credit spreads, breadth) | Model is blind to the regime shifts the Economics Brief identifies as critical. |
| **Fixed 1.0%–1.5% targets / 1.5% stop** | Does not adapt to volatility; Economics Brief shows this is a primary cause of weak edge. |
| **Price-only regime logic** | SPY above 200-SMA ≠ favorable conditions for low-beta names (narrow breadth, rising rates, strong dollar). |
| **10-year lookback includes 2020–2021 zero-rate era** | Patterns from that regime pollute training for today’s higher-rate environment. |
| **No ATR or volatility-scaled risk features** | Cannot implement the adaptive targets/stops the Economics Brief recommends. |
| **No point-in-time macro alignment rules** | Risk of look-ahead bias if macro data is ever added. |

---

### 4. Conditions That Must Be Met Before a Promotion Vote

1. **Produce a validation report with:**
   - Out-of-sample win rate (at the 0.56 probability threshold)
   - Net expectancy per trade *after* estimated slippage + commissions
   - Maximum peak-to-trough drawdown in the validation window
   - All three must clear the gates simultaneously.

2. **Retrain with at minimum:**
   - `atr_20d` / `atr_pct_20d` for volatility-scaled targets and stops
   - `vix`, `treasury_10y`, `fed_funds_rate`, `cpi_yoy` (with strict as-of-date alignment)
   - `beta_90d_x_regime` interaction term
   - Shortened/reweighted lookback (4–5 years or exponential decay weighting)

3. **Regime-stratified backtest:** Show win rate, expectancy, and drawdown **separately** for bull, neutral, and bear regimes (using the enhanced regime definition).

4. **Feature-name mapping:** Replace `f_0`…`f_14` in `train_metrics.json` with actual column names from `FEATURE_COLUMNS` plus new macro features.

5. **Paper-trade the revised candidate** for at least 20–30 live trades (or a full regime cycle) before any promotion review.

---

### 5. One-Sentence Summary for Decision-Makers

The candidate model shows only a coin-flip-plus edge (0.574 ROC-AUC), lacks the three mandatory promotion metrics (win rate, expectancy, drawdown), and is built on a feature set that ignores the macro regime drivers that now dominate low-beta stock behavior — **do not promote; rebuild with adaptive risk, macro features, and regime-stratified validation first.**

## 6. Risk & Execution Guardrail Review
# RISK MANAGEMENT & TRADE EXECUTION REVIEW  
**Project:** Investment_Model_ML  
**Date:** 2026-12-08  
**Role:** Risk Management & Trade Execution Specialist  
**Determination:** **HOLD — NO LIVE CAPITAL ALLOCATION**  
**Capital Preservation Status:** NON-NEGOTIABLE — Current live risk parameters are incompatible with the updated economic principles and the model’s demonstrated edge.

---

## 1. Live Risk Rule Inventory (Grounded in Repo Context)

| Risk Rule / Parameter | Current Value | Source File | Risk Assessment vs. Updated Economic Principles |
|---|---|---|---|
| **Profit target (min)** | 1.0% fixed | `config/strategy_config.py` | **UNSAFE.** Fixed target ignores volatility. In low-VIX regimes a 1.0% two-day move may be statistically unreachable; in high-VIX regimes it is too small to justify risk. |
| **Profit target (max)** | 1.5% fixed | `config/strategy_config.py` | **UNSAFE.** Same as above. No ATR or volatility scaling. |
| **Stop-loss** | 1.5% fixed | `config/strategy_config.py` | **CRITICAL.** Stop equals maximum target → payoff ≈ 1:1 gross. Requires a win rate well above 55% before slippage/commissions. Model ROC-AUC is 0.574 (barely above coin flip). |
| **48-hour auto exit** | `max_auto_hold_hours = 48` | `config/strategy_config.py` | **RISK.** Forced time-based exit regardless of regime, trend, or volatility. May crystallize losses in low-vol or mean-reversion environments. |
| **7-day human sell-approval guard** | `human_review_hold_days = 7` | `config/strategy_config.py` | **PARTIAL GATE.** Comment states: “Require human approval before selling at 7 days.” **Ambiguities:** (a) Does not state whether auto stop-losses are exempt from human approval; (b) no rule for holding *beyond* 7 days; (c) no escalation path if the human approver is unavailable. |
| **Minimum entry probability** | 0.56 | `config/strategy_config.py` | **UNSAFE.** With `val_roc_auc = 0.574`, predicted probabilities are likely uncalibrated. This filter admits noise or rejects viable setups. |
| **Allowed entry regimes** | `[1, 2]` (neutral, bull) | `config/strategy_config.py` | **RISK.** Price-only SPY regime logic. SPY can be “bull” while low-beta names are under pressure from rising rates, strong dollar, or narrow breadth. Regime misclassification risk is high. |
| **Max position weight** | 0.12 (12%) | `config/strategy_config.py` | **MODERATE.** No sector or correlation caps; eight low-beta names can still move together in rate-sensitive sectors (utilities, staples). |
| **Max positions** | 8 | `config/strategy_config.py` | **MODERATE.** No limit on sector concentration within the eight names. |
| **Max allowed drawdown** | 0.08 (8%) | `config/strategy_config.py` | **GATE.** Scope **Not found in repo context** (account-level? per-position? per-day?). No automatic trading halt or human review procedure defined upon breach. |

---

## 2. Safety Risks Flagged (Capital Preservation Focus)

### Risk 1 — Fixed 1:1 Payoff vs. Coin-Flip Edge (CRITICAL)
- **Repo basis:** `target_profit_min/max = 0.010/0.015`; `stop_loss_pct = 0.015`; `val_roc_auc = 0.574`.
- **Why it breaches capital preservation:** A 1.5% stop and 1.5% max target create a roughly 1:1 risk/reward. After estimated slippage and commissions on fast-turnover trades, the breakeven win rate is materially above 55%. A model with 0.574 ROC-AUC cannot reliably deliver that.  
- **Economic principle conflict:** Fixed targets/stops do not scale with volatility (ATR), as flagged in the Economics Brief.

### Risk 2 — Volatility-Blind Exits (CRITICAL)
- **Repo basis:** Hard-coded `stop_loss_pct` and `target_profit` with no ATR, VIX, or volatility regime input.
- **Why it breaches capital preservation:** In low-volatility regimes, stops are hit by normal noise; in high-volatility regimes, targets are too small to capture sufficient edge.  
- **Not found in repo context:** ATR-based stop/target logic, VIX entry filter, dynamic position sizing.

### Risk 3 — Regime Misclassification (HIGH)
- **Repo basis:** `allowed_entry_regimes = [1, 2]`; regime derived only from `spy_spread_200` (±2% from 200 SMA).
- **Why it breaches capital preservation:** SPY above its 200-day SMA does not guarantee low-beta participation. Narrow breadth, widening credit spreads, or a surging dollar can leave low-beta names vulnerable even in a “bull” regime.  
- **Not found in repo context:** Macro regime overlay (credit spreads, DXY, yield curve, breadth), bear-regime mean-reversion rules.

### Risk 4 — Missing Promotion Metrics (HIGH)
- **Repo basis:** `train_metrics.json` contains only `val_roc_auc` and `val_log_loss`.
- **Why it breaches capital preservation:** The three hard promotion gates — win rate ≥ 0.52, expectancy ≥ +0.0015, drawdown ≤ 0.08 — are **absent**. No promotion decision can be validated.  
- **Not found in repo context:** Win rate, net expectancy after costs, maximum peak-to-trough drawdown in validation output.

### Risk 5 — Human Approval Gate Ambiguity (HIGH)
- **Repo basis:** `human_review_hold_days = 7` with comment “Require human approval before selling at 7 days.”
- **Why it breaches capital preservation:** The guard covers only a sell decision at day 7. It does not explicitly require human approval for: (a) stop-loss triggers before day 7, (b) holding beyond day 7, or (c) entry decisions.  
- **Not found in repo context:** Explicit human-approval workflow for stop-loss execution, escalation path for unavailable approvers, weekend/holiday coverage.

### Risk 6 — Stale Lookback Window (MEDIUM)
- **Repo basis:** `LOOKBACK_YEARS = 10` in `ml_pipeline/config.py`.
- **Why it breaches capital preservation:** A 10-year window includes the 2020–2021 zero-rate era. If 2026 is a higher-rate regime, those patterns are misleading noise.  
- **Not found in repo context:** Regime-weighted sampling or lookback decay.

### Risk 7 — No Macro Features / Look-Ahead Bias Risk (MEDIUM)
- **Repo basis:** `FEATURE_COLUMNS` contains only price, volume, beta, and SPY regime.
- **Why it breaches capital preservation:** The model is blind to Fed policy, inflation, credit conditions, and breadth — the exact drivers the Economics Brief identifies as critical for low-beta names.  
- **Not found in repo context:** Macro feature columns, point-in-time macro alignment rules to prevent look-ahead bias.

---

## 3. Human Approval Gates — Required Before Any Execution

Capital preservation and human approval gates are non-negotiable. The following gates must be enforced **immediately** and remain in force until the model is rebuilt and paper-traded.

| Gate | Trigger | Required Action | Repo Context Status |
|---|---|---|---|
| **Gate 1 — Pre-Entry Regime Sign-Off** | Any new entry | Human must approve regime classification using **both** price (SPY vs. 200 SMA) **and** macro (rates, inflation, credit spreads, breadth, dollar). `allowed_entry_regimes = [1,2]` alone is insufficient. | `allowed_entry_regimes` exists; macro overlay **Not found in repo context**. |
| **Gate 2 — Entry Probability Override** | Model probability ≥ 0.56 | Human must independently confirm the setup. The 0.56 threshold is not a substitute for judgment given 0.574 ROC-AUC. | `min_entry_probability = 0.56` exists. |
| **Gate 3 — Stop-Loss Execution** | Any stop-loss trigger | **Recommend manual execution only** until an automated stop protocol is documented, backtested, and human-signed. No auto stop-loss without prior human risk-committee approval. | `stop_loss_pct = 0.015` exists; human stop-loss workflow **Not found in repo context**. |
| **Gate 4 — 7-Day Human Sell Review** | Position held 7 days | Human approval required before selling at day 7 (per config). Additionally, human approval required to **hold beyond** day 7; no automatic extension. | `human_review_hold_days = 7` exists; beyond-7-day rule **Not found in repo context**. |
| **Gate 5 — Position & Drawdown Limits** | Breach of `max_position_weight` (12%), `max_positions` (8), or `max_allowed_drawdown` (8%) | Immediate trading halt. All new orders suspended pending human risk-committee review and written approval to resume. | Limits exist; halt/escalation procedure **Not found in repo context**. |
| **Gate 6 — Model Promotion** | Challenger-to-champion vote | Prohibited until validation report shows win rate, net expectancy after costs, and max drawdown — all three clearing gates simultaneously in regime-stratified tests. | Promotion thresholds exist in config; required metrics **Not found in repo context**. |

---

## 4. Required Parameter Changes Before Live Capital Allocation

1. **Replace fixed profit targets** with volatility-based targets (e.g., 1.0x–1.5x of 20-day ATR).
2. **Replace fixed stop-loss** with volatility-adjusted stop (e.g., 1.5x–2x of daily ATR).
3. **Add a VIX entry filter** — skip new entries if VIX is below a verified threshold (e.g., VIX < 12) because 48-hour 1–1.5% moves may be statistically rare.
4. **Add macro regime overlay** — entry allowed only when price regime and macro regime (rates, credit, breadth) agree.
5. **Shorten/reweight lookback** — reduce `LOOKBACK_YEARS` from 10 to 4–5 years, or apply exponential decay to downweight the zero-rate era.
6. **Add macro features** — VIX, 10Y Treasury, Fed funds rate, CPI/PCE, credit spreads, DXY, advance-decline ratio — with strict point-in-time alignment.
7. **Produce regime-stratified validation** — win rate, expectancy, and drawdown reported separately for bull, neutral, and bear markets.

---

## 5. Not Found in Repo Context

The following items are **absent** from the provided repository snapshot and must be created or explicitly defined before live trading:

- Transaction cost / slippage assumptions per trade  
- Win rate, net expectancy, and maximum drawdown in `train_metrics.json`  
- ATR or volatility-scaled risk parameters  
- Macro feature columns (Fed funds, CPI, 10Y/2Y yields, VIX, DXY, credit spreads, breadth)  
- Point-in-time macro alignment / look-ahead bias prevention rules  
- Explicit human-approval workflow for stop-losses and 7-day holds  
- Scope of `max_allowed_drawdown` (account-level vs. position-level vs. daily)  
- Sector or correlation concentration limits within the 8-position cap  
- Paper-trade performance log  
- Escalation path for unavailable human approvers  

---

## 6. Immediate Risk Actions (Next 5 Business Days)

1. **Verify live macro figures** as of 2026-12-08: Fed funds rate, 10Y/2Y Treasury, headline/core CPI, unemployment, VIX, DXY, credit spreads.  
2. **Classify current regime** using price + macro overlay; document any regime misclassification risk for low-beta names.  
3. **Suspend all live order routing.** Paper-trade only.  
4. **Require human sign-off** on any simulated exit before 48 hours and at the 7-day mark.  
5. **Commission a validation report** with win rate, net expectancy after costs, and drawdown — stratified by regime.  

---

## 7. Decision Summary

| Decision | Status |
|---|---|
| **Live Trading** | **PROHIBITED** until Section 4 changes are implemented and validated. |
| **Challenger Promotion** | **REJECTED.** 0.574 ROC-AUC; missing win rate, expectancy, and drawdown metrics. |
| **Human Approval** | **REQUIRED** for all entries, exits, stop-losses, and limit breaches until automated controls are re-engineered. |
| **48-Hour Auto Exit** | **SUSPENDED** as an unconditional rule; human review required before any forced exit. |
| **7-Day Sell Guard** | **ENFORCED** as written, but extended to require human approval to hold beyond 7 days. |

**Bottom line:** The current configuration exposes capital to a fixed 1:1 payoff structure driven by a model with negligible edge, no macro awareness, and incomplete human-approval governance. No live capital should be allocated until the risk parameters are made adaptive, the promotion gates are satisfied with real metrics, and human approval gates are explicitly documented and enforced.
