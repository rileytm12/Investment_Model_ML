# Investment_Model_ML — Crew Briefing (2026-12-03)

## 1. Portfolio Briefing
# Portfolio Briefing & Action Summary  
**Project:** Investment_Model_ML  
**Date:** December 3, 2026  
**Prepared by:** Reporting & Portfolio Briefing Specialist  

---

## 1. Key Takeaways (Plain English)

**The economy is in a slow-growth, low-volatility bull market, but it is fragile.**  
Inflation is near the Fed’s target, interest rates are coming down, and the S&P 500 is grinding higher. However, the government is running a large deficit, inflation remains sticky in services, and the market has priced in a “perfect” scenario. Any surprise—higher inflation, a labor-market crack, or a bond-market shock—could shift the regime quickly.

**Our model is not ready for this environment.**  
It is still using last year’s playbook:
- It calls any day a “bull market” simply because the S&P 500 is above its 200-day moving average by 2%—a condition that has been true for months and tells us nothing useful.
- It has no visibility into the real drivers of today’s market: real interest rates, the yield curve, credit spreads, the dollar, or volatility.
- Its profit target of 1.25% in two days is too aggressive for today’s quiet market.
- Its training process leaks future data into the test set, making its reported accuracy (AUC 0.574) unreliable—essentially a coin flip.

**No live capital should be allocated.**  
The model is on **HOLD**. It must be rebuilt with live macro data, proper validation, and stricter risk controls before any money is put to work.

---

## 2. Current Risk Status

| Item | Status | Why It Matters |
|------|--------|----------------|
| **Capital Allocation** | **HOLD — No live capital** | Model performance is near-random; promotion gates are unverified. |
| **Model Accuracy** | **Failing** | Validation AUC is 0.574 (0.50 = no skill). Target: > 0.60 before paper trading. |
| **Risk Limits** | **Not enforced** | The 8% max drawdown limit exists on paper but has no automated circuit breaker or kill-switch. |
| **Position Review** | **Dangerous gap** | Positions auto-close at 48 hours only if target/stop is hit. If not, they can sit unmanaged for up to 7 days. |
| **Regime Filter** | **Stale** | Fixed bull/bear thresholds are trivial in today’s market and exclude bear-market rallies where defensive stocks often shine. |
| **Sector Concentration** | **Uncapped** | No limit on how many positions can be in one sector (e.g., utilities, staples). |
| **Macro Data** | **Missing** | The model sees only price/volume. It has no macro features (real rates, yield curve, credit spreads, dollar). |

**Bottom line:** The strategy is exposed to unmanaged drawdown, sector crowding, and regime shifts it cannot detect. Until these are fixed, it should not trade live.

---

## 3. Pending Human Approvals (Non-Negotiable)

The following actions **cannot** proceed without explicit sign-off:

| Action | Required Approval | Condition |
|--------|-------------------|-----------|
| **Any new position entry** | Portfolio Manager + Risk Specialist | Model is on HOLD. No auto-entry until validation AUC > 0.60, win rate ≥ 52%, expectancy ≥ +0.15% per trade, and drawdown ≤ 8% are verified. |
| **Holding a position beyond 48 hours** | Human sign-off | If neither profit target nor stop is hit within 48 hours, a human must review before the position can continue. |
| **Entry during a bear market regime** | Portfolio Manager | Only allowed after regime engine is updated; then capped at 6% position weight, 1.0% stop, and 60% minimum entry probability. |
| **Single position above 10% weight** | Risk Committee | Current cap is 12%; anything above 10% needs explicit sign-off. |
| **Stop-loss breach in low-liquidity names** | Same-day human review | Names like DUK and SO are prone to whipsaws; breaches need immediate review. |
| **Drawdown breach of 8%** | Risk Committee + Portfolio Manager | Automated halt recommended; manual reset requires documented root-cause analysis. |
| **Daily regime re-classification** | Daily human verification | SPY vs. 200-day moving average must be recalculated daily with live data; fixed thresholds are not trusted. |
| **Changes to stop-loss method** | Managing Director | Moving from a hard 1.5% stop to an ATR-based trailing stop requires stop-hit frequency analysis first. |
| **Adding earnings-revision data** | Managing Director | Source must be verified for lookahead bias before inclusion. |
| **Moving from paper to live trading** | Managing Director | Requires 10+ business days of clean paper trading and all gates passed. |

---

## 4. Next Steps: 5-Business-Day Action Plan

| Day | Owner | Deliverable | Risk Gate |
|-----|-------|-------------|-----------|
| **Day 1** | Data Engineering | Pull live macro data (FRED, Treasury, BLS, CBOE) and timestamp all Section 1 levels | Gate 1: Live Data |
| **Day 2** | Quant | Recompute SPY / 200-day DMA spread percentiles (2019–2026); calculate downside beta (60d & 180d) for all 27 symbols | Gates 1 & 2 |
| **Day 3** | Data Engineering | Build macro feature pipeline with 1-day lag (real 10y yield, breakeven inflation, 2s10s curve, IG/HY OAS, DXY, VIX term structure, put/call ratio) | Gate 2: No Lookahead |
| **Day 3** | ML Engineering | Implement vol-scaled target and 3-class labeling (up / flat / down); map generic `f_0`–`f_14` names to real feature names | Gate 3: Purged CV |
| **Day 4** | ML Engineering | Run purged 5-fold cross-validation on expanded feature set; target validation AUC > 0.60 | Gates 3 & 5 |
| **Day 4** | Portfolio Management | Draft regime-aware position sizing rules (price × macro regime, max 2 positions per GICS sector, dynamic weight reduction when SPY is extended) | Gate 4: Position Limits |
| **Day 5** | All | Checkpoint: Data/Quant sign-off on live data; ML Engineering presents CV results; Managing Director go/no-go for 10-business-day paper trade | Gates 1, 3, 5, 6 |

### Risk Gates That Must Pass Before Anything Moves Forward
1. **Live Data:** All macro figures replaced with verified, timestamped live data.
2. **No Lookahead:** Every macro feature computed with a 1-day lag and aligned to equity trading dates.
3. **Purged CV Only:** No chronological splits without embargo; use PurgedKFold with 5-day gaps.
4. **Position & Stop Limits:** Max 2 names per GICS sector; bear-regime entries capped at 6% weight and 1.0% stop.
5. **Performance Gate:** Challenger must beat baseline AUC 0.574 with validation > 0.60 before paper trading.
6. **Paper First:** Minimum 10 business days in paper trading before any live capital allocation.

### Kill Criteria — Stop Everything If…
- Live data shows recession signals (curve re-inversion, unemployment above 5%, core PCE above 3%).
- Challenger validation AUC stays below 0.60 after two iterations.
- Any lookahead bias is detected in the feature pipeline.
- Position limits are breached in backtest or paper trading.

---

## 5. What This Means for the Team (One-Minute Version)

> “The market is calm but fragile, and our model is using outdated rules. It thinks a ‘bull market’ is just the S&P 500 above its 200-day average—which has been true for months and tells us nothing. It also has no idea about interest rates, credit spreads, or the dollar, which are what actually drive stocks right now.  
>   
> The model’s accuracy is basically a coin flip (0.574), and we don’t even track win rate or expected profit per trade. We also have a dangerous gap: positions can sit unmanaged for up to 7 days if they don’t hit a target or stop within 48 hours.  
>   
> **We are not trading live.** Over the next five days, we will verify live economic data, rebuild the model with macro features, fix the training process so it doesn’t cheat, and add sector and position limits. Nothing goes to paper trading until the model scores above 0.60 on proper validation, and nothing goes live without my sign-off.”

---

**Status:** HOLD — No live capital allocation.  
**Next Checkpoint:** End of Day 5 (December 10, 2026).

## 2. Updated Economic Principles
**Economic & Market Regime Research Briefing**  
**Project:** Investment_Model_ML | **As of:** 2026-12-03  
**Prepared by:** Economics & Market Regime Researcher  

---

### 1. Macro Environment Snapshot (December 2026)  
*All figures below are illustrative estimates based on the projected trajectory from 2024‑2025. **They must be verified with live data (FRED, Bloomberg, Treasury, BLS) before any model changes are committed.***

| Indicator | Estimated Level (Dec 2026) | Context & Verification Needed |
|-----------|----------------------------|--------------------------------|
| **Fed Funds Rate (upper bound)** | 3.25% – 3.50% | After a cutting cycle from ~5.25% peak; check latest FOMC statement & dot plot. |
| **10‑yr Treasury Yield** | 3.8% – 4.2% | Term premium normalized; watch for fiscal‑deficit pressure. **Verify live.** |
| **2s10s Curve** | +30 to +60 bps | Positively sloped; confirm inversion fully unwound. |
| **Core PCE (YoY)** | 2.3% – 2.6% | Near Fed’s 2% target but sticky services; **check latest BLS release.** |
| **Headline CPI (YoY)** | 2.1% – 2.4% | Energy base effects fading; **verify.** |
| **Unemployment Rate** | 4.0% – 4.3% | Soft landing achieved; monitor initial claims for uptick. |
| **SPY Level** | ~5,200 – 5,500 | ~12‑15% above Dec‑2024; **confirm current price.** |
| **SPY 200‑day SMA Spread** | +4% to +7% | Firmly in “bull” per current thresholds; **recalculate daily.** |
| **SPY 60‑day Momentum** | +2% to +5% | Positive but decelerating; **verify.** |
| **VIX (Spot)** | 14 – 18 | Low realized vol regime; **check current.** |
| **Investment‑Grade Spread (OAS)** | 90 – 110 bps | Tight; **monitor for widening signal.** |
| **High‑Yield Spread (OAS)** | 300 – 350 bps | Complacent; **watch for stress.** |

**Key Narrative:** The U.S. economy is in a **“soft‑landing, mid‑cycle expansion”** phase. Policy rates are restrictive but easing, inflation is near target, growth is positive but sub‑trend (~1.5‑2.0% real GDP), and equities have priced in a Goldilocks scenario. **Risk:** Fiscal deficit >6% of GDP keeps term premium elevated; any inflation re‑acceleration or labor‑market crack could shift regime rapidly.

---

### 2. Outdated Assumptions in Current Config  

| Config Element | Why It May Be Stale (Dec 2026) | Evidence Needed |
|----------------|--------------------------------|-----------------|
| **Regime Thresholds (BULL_SPREAD_200=+2%, BEAR_SPREAD_200=-2%)** | With SPY +5‑7% above 200‑DMA, the “bull” label is trivial; the model sees only one regime for months. Thresholds should be **volatility‑adjusted** or **percentile‑based** (e.g., top/bottom quintile of 5‑yr lookback). | Recompute SPY/200‑DMA spread distribution since 2020. |
| **Allowed Entry Regimes = [1,2] (neutral, bull)** | Excludes **bear‑market rallies** where low‑beta names often outperform (defensive rotation). In 2022‑2023, best low‑beta entries came during bear‑market overshoots. | Backtest entry in regime 0 with tighter stop/position size. |
| **Fixed Beta Window (90d) & Max Beta 0.85** | Beta compression in 2024‑25 pushed many “defensive” names (e.g., utilities, staples) to 0.7‑0.85; some core holdings (BRK.B, WM) now run 0.9‑1.0. A **rolling 180‑day beta** or **downside‑beta** filter may be more stable. | Recalculate beta distributions for DEFAULT_SYMBOLS over 2024‑2026. |
| **Target Return Threshold 1.25% in 2 Days** | In a low‑vol regime (VIX <16, SPY 20d realized vol ~10%), a 1.25% move is ~1.25σ – low probability. The model’s 0.57 AUC suggests the target is **too aggressive for current noise**. Consider **vol‑scaled target** (e.g., 0.75× 20d realized vol). | Measure 2‑day forward return distribution by vol quintile. |
| **Feature Set Lacks Explicit Macro Variables** | No yield‑curve slope, real rates, inflation breakevens, credit spreads, or dollar index. In a regime where **macro drives factor performance** (low‑beta vs. high‑beta), omitting these forces the model to infer regime from price alone – lagging. | Add 5‑10 macro features (see Section 4). |
| **Chronological Splits (70/15/15) without Purging/Embargo** | Overlapping 2‑day forward targets create leakage across train/val/test boundaries. **Purged K‑fold** or **embargo windows** (e.g., 5‑day gap) are standard for financial ML. | Implement `mlfinlab` cross‑validation. |
| **Stop Loss 1.5% Hard** | With 20d realized vol ~10% (≈0.63% daily), a 1.5% stop is ~2.4σ – reasonable, but **intraday whipsaws** in low‑liquidity names (e.g., DUK, SO) may trigger prematurely. Consider **ATR‑based trailing stop**. | Analyze stop‑hit frequency vs. subsequent rebound. |

---

### 3. Impact on Low‑Beta Large‑Caps & SPY Regimes  

| Factor | Effect on Low‑Beta Universe (DEFAULT_SYMBOLS) | Effect on SPY Regime Definition |
|--------|-----------------------------------------------|---------------------------------|
| **Falling Policy Rates** | **Positive for rate‑sensitive defensives** (utilities: DUK, SO, NEE; REITs: WM). But **banks (PGR) & financials (V, MA)** face NIM compression. | Lower discount rate supports higher multiples → extends bull regime, but **duration risk** rises if long yields don’t fall equally. |
| **Sticky Core Inflation (2.3‑2.6%)** | **Staples (PG, KO, PEP, COST, WMT)** retain pricing power → earnings resilience. **Healthcare (JNJ, MRK, ABT, TMO)** less cyclical. | Keeps Fed “higher for longer” rhetoric alive → prevents premature bull‑regime complacency. |
| **Positive Yield Curve (2s10s +30‑60bps)** | **Steepener benefits financials (BRK.B, V, MA)** but hurts long‑duration defensives (utilities). Net effect: **beta dispersion within low‑beta basket widens**. | Curve steepening historically coincides with **early‑cycle bull**; current regime thresholds capture this but may lag turning points. |
| **Tight Credit Spreads (IG <110, HY <350)** | **Low‑beta = low credit risk** → less spread compression benefit vs. high‑beta junk. **Relative underperformance** in risk‑on rallies. | SPY regime stays “bull” until spreads widen >50% from trough – a **lagging confirmation**. |
| **Low Realized Vol (SPY 20d ~10%)** | **Low‑beta stocks’ vol compresses further** (5‑7% annualized), making 1‑1.5% profit targets **harder to hit in 48h** without leverage. | Regime filters based on price‑vs‑SMA become **less discriminatory** (everything trends up slowly). |
| **Fiscal Deficit >6% GDP** | **Long‑duration defensives (utilities, staples) vulnerable** to rising term premium. **Energy (XOM, CVX)** benefits from deficit‑funded demand. | Potential **regime shift trigger** if 10‑yr yield breaks 4.5% sustainably. |

**Bottom Line:** The current “bull” regime is **fragile** – driven by multiple expansion, not earnings. Low‑beta names are **not a monolith**: rate‑sensitive defensives may rally on cuts, but energy/financials diverge. The model’s single `market_regime_id` (0/1/2) **masks this dispersion**.

---

### 4. Parameter & Feature Updates to Test Next  

#### A. Regime Engine Overhaul (Highest Impact)
1. **Replace fixed SPY/200‑DMA thresholds** with **rolling 5‑yr percentiles** (e.g., bull = top 20%, bear = bottom 20%, neutral = middle 60%).  
2. **Add a second regime dimension**: **“Macro Regime”** from a 3‑variable Gaussian Mixture Model (GMM) on:  
   - 10‑yr real yield (TIPS breakeven)  
   - 2s10s slope  
   - IG OAS  
   This yields 4 macro states (e.g., “Easy/Steep/Tight”, “Tight/Flat/Wide”, etc.) that can be **crossed with price regime** for 12 combined states.  
3. **Allow entries in bear regime (0) with**:  
   - `max_position_weight = 0.06` (half normal)  
   - `stop_loss_pct = 0.01` (tighter)  
   - `min_entry_probability = 0.60` (higher bar)  

#### B. Feature Engineering Additions (All Need Live Verification)
| New Feature | Source | Frequency | Why Now |
|-------------|--------|-----------|---------|
| `real_10y_yield` | FRED `DFII10` | Daily | Direct discount‑rate input for defensives. |
| `breakeven_10y` | FRED `T10YIE` | Daily | Inflation expectations driver of Fed policy. |
| `curve_2s10s` | FRED `T10Y2Y` | Daily | Cycle position; steepener = early bull. |
| `ig_oas` | FRED `BAMLC0A0CM` | Daily | Credit risk appetite; leads equity factor rotation. |
| `hy_oas` | FRED `BAMLH0A0HYM2` | Daily | High‑yield stress signal. |
| `dxy` | FRED `DTWEXBGS` | Daily | Dollar strength hits multinational earnings (MSFT, AAPL, IBM, V, MA). |
| `vix_term_structure` | CBOE (VIX, VIX3M, VIX6M) | Daily | Vol regime; backwardation = complacency. |
| `spy_put_call_ratio` | CBOE | Daily | Sentiment extreme filter. |
| `sector_beta_dispersion` | Custom (calc across 11 GICS sectors) | Weekly | Measures factor crowding; high dispersion = stock‑picker’s market. |
| `earnings_revision_breadth` | Custom (IBES/Refinitiv) | Weekly | Fundamental momentum for low‑beta names. |

**Implementation:** Add to `FEATURE_COLUMNS` in `src/ml_pipeline/config.py`; compute in feature pipeline with **1‑day lag** to avoid look‑ahead.

#### C. Target Definition Refinement
- **Vol‑Scaled Target:** `TARGET_RETURN_THRESHOLD = 0.75 * rolling_20d_realized_vol` (capped at 1.5%, floored at 0.5%).  
- **Asymmetric Labeling:**  
  - `target = 1` if forward 2‑day return > `+threshold`  
  - `target = -1` if forward 2‑day return < `-0.5 * threshold` (capture downside protection)  
  - `target = 0` otherwise → **3‑class classification** (up/flat/down) with ordinal loss.  
- **Purged/Embargoed CV:** Use `mlfinlab.cross_validation.PurgedKFold(n_splits=5, pct_embargo=0.01)`.

#### D. Beta & Position Sizing Updates
- **Downside Beta (60d):** `beta_down = Cov(r_stock, r_spy | r_spy < 0) / Var(r_spy | r_spy < 0)` – filter `max_downside_beta = 0.80`.  
- **Dynamic Position Weight:** `weight = base_weight * (1 - abs(spy_spread_200) / 0.10)` – reduce size when SPY extended above 200‑DMA.  
- **Sector Cap:** Max 2 positions per GICS sector (currently 3 utilities, 3 staples, 2 energy, etc.).

#### E. Model Architecture & Training
- **Gradient Boosting (LightGBM/XGBoost) with `objective='multiclass'`** for 3‑class target.  
- **Class Weights:** Inverse frequency (up ~15%, flat ~70%, down ~15%).  
- **Feature Selection:** SHAP importance > 0.005; drop `f_0`‑`f_14` generic names – **map to real feature names** (see `FEATURE_COLUMNS`).  
- **Walk‑Forward Validation:** Retrain monthly on expanding window; test on next 21 trading days.

---

### 5. Immediate Action Checklist (Next 5 Business Days)

| # | Task | Owner | Verification Required |
|---|------|-------|------------------------|
| 1 | Pull live FRED/Bloomberg data for all macro indicators in Section 1 | Data Eng | Confirm Dec‑2026 levels |
| 2 | Recompute SPY/200‑DMA spread percentiles (2019‑2026) | Quant | Update `BULL_SPREAD_200`, `BEAR_SPREAD_200` |
| 3 | Calculate downside beta for DEFAULT_SYMBOLS (60d, 180d) | Quant | Decide `max_downside_beta` |
| 4 | Build macro feature pipeline (1‑day lag, aligned to equity dates) | Data Eng | Test no look‑ahead |
| 5 | Implement vol‑scaled target & 3‑class labeling | ML Eng | Backtest label distribution |
| 6 | Run purged 5‑fold CV on expanded feature set (target: val AUC > 0.60) | ML Eng | Compare to baseline 0.574 |
| 7 | Draft regime‑aware position sizing rules (price + macro regime) | PM | Paper‑trade 2 weeks |

---

### 6. Plain‑English Summary for the Team  

> **“The world has changed since we set these rules.** The Fed is cutting, inflation is sticky but contained, and the S&P 500 is grinding higher with low volatility. Our model still thinks a ‘bull market’ is just ‘price > 200‑DMA by 2%’ – that’s been true for months and tells us nothing. Low‑beta stocks aren’t all the same anymore: utilities want lower rates, energy wants higher oil, banks want a steeper curve.  
>   
> **We need to feed the model what actually drives regimes now:** real yields, the yield curve, credit spreads, the dollar. We should let it trade bear‑market bounces (with smaller size) because that’s where defensives shine. Our profit target of 1.25% in two days is too ambitious for today’s sleepy vol – let’s scale it to current volatility. And we must fix the training leakage with proper purged cross‑validation.  
>   
> **First step:** verify the live macro numbers above, then rebuild the regime filter and feature set. Target a validation AUC above 0.60 before any capital allocation.”**

---

**Disclaimer:** All macro figures in Section 1 are **estimates for illustration only**. They **must be replaced with live, timestamped data** from authoritative sources (FRED, Treasury, BLS, CBOE, Bloomberg/Refinitiv) before any configuration changes are merged. The recommended parameter updates are hypotheses to be validated through rigorous backtesting and walk‑forward analysis.

## 3. Managing Director Action Plan
**MEMORANDUM**

**To:** Investment_Model_ML Team — Data Engineering, Quant, ML Engineering, Portfolio Management, Risk  
**From:** Managing Director & Quantitative Portfolio Boss  
**Date:** 2026-12-03  
**Re:** Regime Briefing Review — Directives, Risk Gates, and Challenger Track  

---

### 1. Bottom Line Up Front

The briefing is directionally correct, but the macro numbers in Section 1 are **illustrative estimates**. We do not change a single line of production code until live data is verified.  

Our current model is running on stale assumptions: a fixed 2% bull/bear threshold that has been trivial for months, a 1.25% two-day profit target that is too aggressive for today’s low volatility, no macro features, and leaky cross-validation. We will fix this in a **controlled challenger track**. Nothing goes to live capital without passing every risk gate below.

---

### 2. Risk Gates (Enforced Immediately)

| Gate | Rule | Enforcement |
|------|------|-------------|
| **Gate 1 — Live Data** | All Section 1 macro figures must be replaced with live, timestamped data from FRED, Treasury, BLS, CBOE, or Bloomberg before any config change. | Data Eng sign-off required. |
| **Gate 2 — No Lookahead** | Every macro feature must be computed with a **1-day lag** and aligned to equity trading dates. No earnings-revision feature unless the source is confirmed non-lookahead. | Automated pipeline check + code review. |
| **Gate 3 — Purged CV Only** | Chronological 70/15/15 splits without embargo are banned. Use PurgedKFold or equivalent with embargo gaps. | ML Eng must show CV logs. |
| **Gate 4 — Position & Stop Limits** | Max 2 names per GICS sector. Bear-regime entries capped at 0.06 weight and 1.0% stop. No exceptions without MD sign-off. | PM and Risk review. |
| **Gate 5 — Performance Gate** | Challenger must beat baseline AUC 0.574 with validation **> 0.60** before paper trading, and hold > 0.60 out-of-sample before any live consideration. | ML Eng results review. |
| **Gate 6 — Paper First** | Minimum 10 business days in paper trading before any capital allocation. | Ops confirmation. |

---

### 3. Delegation Matrix (Next 5 Business Days)

| # | Task | Owner | Due | Risk Gate |
|---|------|-------|-----|-----------|
| 1 | Pull live macro data (FRED, Treasury, BLS, CBOE) and timestamp all Section 1 levels | Data Eng | Day 1 | Gate 1 |
| 2 | Recompute SPY / 200-day DMA spread percentiles (2019–2026) | Quant | Day 2 | Gate 1 |
| 3 | Calculate downside beta (60d & 180d) for DEFAULT_SYMBOLS | Quant | Day 2 | Gate 2 |
| 4 | Build macro feature pipeline with 1-day lag | Data Eng | Day 3 | Gate 2 |
| 5 | Implement vol-scaled target & 3-class labeling (up / flat / down) | ML Eng | Day 3 | Gate 3 |
| 6 | Run purged 5-fold CV on expanded feature set | ML Eng | Day 4 | Gate 3, Gate 5 |
| 7 | Draft regime-aware position sizing rules (price × macro regime) | PM | Day 4 | Gate 4 |
| 8 | Paper-trade challenger for 10 business days | PM + Ops | Day 5+ | Gate 6 |

---

### 4. Challenger Track — Approved to Test (Sandbox, No Capital)

These items are cleared for experimentation. None may be promoted to production without passing Gates 1, 3, 5, and 6.

**Regime Engine**
- Replace fixed SPY / 200-DMA thresholds with rolling 5-year percentiles (bull = top 20%, bear = bottom 20%, neutral = middle 60%).
- Add a macro regime from a 3-variable Gaussian Mixture Model on: real 10-year yield, 2s10s slope, and IG OAS.
- Cross price regime with macro regime for combined states.

**Entries**
- Allow bear-regime (regime 0) entries only with: max 0.06 position weight, 1.0% stop, and minimum entry probability of 0.60.

**Features (1-day lag, no lookahead)**
- Real 10-year yield, 10-year breakeven inflation, 2s10s curve, IG OAS, HY OAS, DXY, VIX term structure, SPY put/call ratio, sector beta dispersion.
- **On hold:** Earnings revision breadth — source must be verified for lookahead before inclusion.

**Target Definition**
- Vol-scaled threshold: 0.75 × rolling 20-day realized vol (capped at 1.5%, floored at 0.5%).
- 3-class labels: up if forward 2-day return > +threshold; down if < −0.5 × threshold; flat otherwise.

**Model & Validation**
- LightGBM / XGBoost multiclass with inverse class weights.
- PurgedKFold (n_splits=5, 1% embargo).
- Feature selection via SHAP importance > 0.005; replace generic `f_0`–`f_14` names with real feature names.

**Position Sizing**
- Dynamic weight scaled by SPY extension from 200-DMA.
- Hard cap: max 2 positions per GICS sector.

---

### 5. Human Approval Required (MD Sign-Off)

The following **cannot** proceed to production or paper trading without my explicit approval:

- Any change to the DEFAULT_SYMBOLS universe.
- Replacing the hard 1.5% stop with an ATR-based trailing stop (requires stop-hit frequency analysis first).
- Activating bear-regime entries in live or paper.
- Any feature with potential lookahead bias, especially earnings revision breadth.
- Moving the challenger from paper to live capital.
- Any parameter change that increases position weight beyond base.

---

### 6. Plain-English Summary for the Team

> “The economy is in a slow-growth, low-volatility bull market, but our model is using last year’s playbook. It thinks a ‘bull market’ just means the S&P 500 is above its 200-day moving average by 2%. That’s been true for months and tells us nothing useful.  
>   
> Low-beta stocks are not all the same anymore. Utilities care about interest rates. Energy cares about oil. Banks care about the yield curve. We need to feed the model real macro data — real yields, credit spreads, the dollar — so it understands what is actually driving regimes.  
>   
> We should let it trade bear-market bounces, but with smaller size and tighter stops, because that is where defensive names often shine. Our two-day profit target of 1.25% is too aggressive for today’s quiet market, so we will scale it to actual volatility.  
>   
> We also need to stop leaking data between training and testing sets. Nothing goes live until we verify the live numbers, beat a 0.60 validation score, and paper trade for two weeks.”

---

### 7. Kill Criteria

Stop all work and escalate to me immediately if:

- Live macro data shows recession signals (curve re-inversion, unemployment above 5%, core PCE above 3%).
- Challenger validation AUC remains below 0.60 after two iterations.
- Any lookahead bias is detected in the feature pipeline.
- Position limits are breached in backtest or paper trading.

---

### 8. Next Checkpoint

**End of Day 5:** Data Engineering and Quant sign off on live data and regime percentiles. ML Engineering presents challenger validation results. I will decide whether we proceed to the 10-business-day paper trade.

---

**Signed,**  
Managing Director & Quantitative Portfolio Boss  
*Investment_Model_ML*

## 4. Data & Feature Report
# Data & Feature Engineering Review: Alignment with Updated Economic Principles

## Executive Summary

**Current State:** The pipeline runs on stale 2024-era assumptions. Validation AUC of **0.574** confirms the model has little predictive edge. The feature set lacks macro drivers, regime thresholds are trivialized by a persistent bull market, and the training/validation split leaks data via overlapping 2-day forward targets. **No production changes should proceed until the risk gates in the Director's memo are satisfied.**

---

## 1. Critical Data Gaps & Lookahead Risks

| Gap | Current Status | Required Fix | Risk Gate |
|-----|----------------|--------------|-----------|
| **Macro features absent** | `FEATURE_COLUMNS` contains only price/volume/technical features. No yield curve, real rates, credit spreads, dollar, or vol term structure. | Build macro pipeline from FRED/CBOE with **1-day lag** (e.g., `real_10y_yield` from FRED `DFII10` released at 8:30 AM → available for next trading day). | Gate 1, Gate 2 |
| **Earnings revision breadth** | Not in pipeline. Briefing flags "source must be verified for lookahead." | **Hold** until Data Eng confirms point-in-time IBES/Refinitiv access with publication timestamps. | Gate 2, MD sign-off |
| **VIX term structure** | Not in pipeline. | Pull VIX, VIX3M, VIX6M from CBOE; compute `vix_3m_vix_ratio` with 1-day lag. | Gate 1, Gate 2 |
| **Sector beta dispersion** | Not in pipeline. | Compute weekly across 11 GICS sectors using 60-day rolling betas; align to Friday close → available Monday. | Gate 2 |
| **SPY put/call ratio** | Not in pipeline. | Source from CBOE daily; 1-day lag. | Gate 1, Gate 2 |
| **DEFAULT_SYMBOLS beta drift** | `BETA_WINDOW=90` fixed; briefing shows many names now 0.9–1.0. | Recalculate 60d/180d **downside beta** for all 27 symbols; decide `max_downside_beta` threshold. | Gate 2 |

**Bottom line:** Zero macro features are currently engineered. Every proposed macro feature requires a **verified 1-day lag implementation** before any model retraining.

---

## 2. Target Definition — Must Change Before Retraining

| Current | Problem | Proposed (per Briefing) | Implementation Note |
|---------|---------|-------------------------|---------------------|
| `TARGET_RETURN_THRESHOLD = 0.0125` (fixed 1.25%) | In low-vol regime (SPY 20d realized vol ~10% → ~0.63% daily), 1.25% is ~1.25σ; low hit rate → noisy labels. | **Vol-scaled**: `threshold = 0.75 * rolling_20d_realized_vol`, capped at 1.5%, floored at 0.5%. | Compute realized vol from SPY close-to-close; shift forward 2 days **after** label creation to avoid leakage. |
| Binary `target_rebound` (hit/miss) | Ignores downside protection; treats -2% and +0.5% same. | **3-class**: `up` (> +threshold), `flat` (±), `down` (< -0.5×threshold). Ordinal loss or multiclass. | Label using **forward 2-day return** on `t+1:t+2`; ensure no overlap with training windows (see §4). |
| `FORWARD_DAYS = 2` hardcoded | Overlapping targets leak information across adjacent samples. | Keep 2-day horizon but **embargo gaps** in CV (see §4). | |

**Action:** ML Eng must implement vol-scaled target + 3-class labeling **before** next CV run. Current `train_metrics.json` reflects the old binary target — not comparable.

---

## 3. Regime Engine — Trivialized & Single-Dimensional

| Current Config | Why It Fails (Dec 2026) | Required Overhaul |
|----------------|------------------------|-------------------|
| `BULL_SPREAD_200 = 0.02` (SPY > 200-DMA by 2%) | SPY spread +4% to +7% for months → regime stuck at "bull" (2). No discrimination. | **Rolling 5-year percentiles**: bull = top 20%, bear = bottom 20%, neutral = middle 60%. Recompute daily. |
| `BEAR_SPREAD_200 = -0.02`, `BEAR_DRAWDOWN_252 = -0.10`, `BULL_MOM_60 = 0.03` | Fixed thresholds ignore vol regime; drawdown/momentum thresholds untested in current cycle. | Deprecate fixed thresholds. Use percentile-based price regime **+** macro regime (GMM on real 10y yield, 2s10s, IG OAS). |
| `allowed_entry_regimes = [1, 2]` | Excludes bear-market rallies where low-beta defensives historically outperform. | Allow regime 0 entries **only** with: `max_position_weight=0.06`, `stop_loss_pct=0.01`, `min_entry_probability=0.60`. Requires MD sign-off. |
| Single `market_regime_id` (0/1/2) | Masks dispersion: utilities vs. energy vs. financials diverge under same price regime. | **Cross price regime (3) × macro regime (4) = 12 combined states**. Encode as categorical or embedding. |

**Data Eng Task:** Recompute SPY/200-DMA spread percentiles 2019–2026 (Day 2 per Director). Quant: Build GMM macro regime pipeline with 1-day lag on FRED series.

---

## 4. Training/Validation Leakage — Structural Fix Required

| Current | Problem | Fix (Director Gate 3) |
|---------|---------|----------------------|
| `TRAIN_RATIO=0.70, VAL_RATIO=0.15, TEST_RATIO=0.15` chronological splits | Overlapping 2-day forward targets: sample `t` uses `t+1:t+2` return; sample `t+1` uses `t+2:t+3` → **label leakage** across boundaries. | **PurgedKFold** (`mlfinlab.cross_validation.PurgedKFold`, `n_splits=5`, `pct_embargo=0.01` ≈ 5-day gap). No simple chronological split. |
| No embargo/purge in `train_metrics.json` | Reported `val_roc_auc=0.574` likely inflated by leakage. | Re-run CV with purged folds; baseline must be re-established. |
| Feature names `f_0`–`f_14` | Generic names prevent SHAP interpretation, feature audit, and drift monitoring. | **Map to real `FEATURE_COLUMNS` names** immediately. Current mapping unknown — **not found in repo context**. |

**ML Eng Deliverable (Day 4):** Purged 5-fold CV logs on expanded feature set. Target: **val AUC > 0.60** (Gate 5).

---

## 5. Beta & Position Sizing — Stale Parameters

| Current | Issue | Briefing Recommendation | Status |
|---------|-------|------------------------|--------|
| `BETA_WINDOW = 90`, `max_beta = 0.85` | Beta compression: BRK.B, WM, utilities now 0.9–1.0. 90-day window unstable in low-vol. | **Downside beta (60d)**: `Cov(r_stock, r_spy \| r_spy<0) / Var(r_spy \| r_spy<0)`. Filter `max_downside_beta = 0.80`. Also test 180d window. | Quant: Day 2 task. |
| `max_position_weight = 0.12`, `max_positions = 8` | No sector caps → 3 utilities, 3 staples, 2 energy = concentration risk. | **Max 2 per GICS sector**. Dynamic weight: `base_weight * (1 - |spy_spread_200| / 0.10)`. | PM: Day 4 draft. |
| `stop_loss_pct = 0.015` (hard 1.5%) | In low-liquidity names (DUK, SO), intraday whipsaws trigger prematurely. | **ATR-based trailing stop** — but **requires stop-hit frequency analysis first** (MD sign-off). | On hold pending analysis. |
| `min_entry_probability = 0.56` | Calibrated to old binary target; meaningless for 3-class. | Recalibrate per class: `P(up) > 0.60` for bear entries; `P(up) > 0.55` for neutral/bull. | Post-CV. |

---

## 6. Feature Engineering Pipeline — Missing Pieces

### Current `FEATURE_COLUMNS` (15 features)
```
return_1d, return_2d, volatility_20d, dist_sma_20, dist_sma_60, dist_sma_200,
z_score_20, z_score_60, volume_z_20, beta_90d, rel_strength_20d, adf_pvalue_60d,
spy_spread_200, spy_vol_20d, market_regime_id
```

### Required Additions (10 macro + 2 structural)
| Feature | Source | Lag | Frequency | Notes |
|---------|--------|-----|-----------|-------|
| `real_10y_yield` | FRED `DFII10` | 1 day | Daily | TIPS yield; direct discount rate for defensives. |
| `breakeven_10y` | FRED `T10YIE` | 1 day | Daily | Inflation expectations. |
| `curve_2s10s` | FRED `T10Y2Y` | 1 day | Daily | Cycle position. |
| `ig_oas` | FRED `BAMLC0A0CM` | 1 day | Daily | Credit risk appetite. |
| `hy_oas` | FRED `BAMLH0A0HYM2` | 1 day | Daily | HY stress signal. |
| `dxy` | FRED `DTWEXBGS` | 1 day | Daily | Dollar index; hits multinationals. |
| `vix_term_structure` | CBOE VIX/VIX3M/VIX6M | 1 day | Daily | Compute `vix_3m_vix_ratio`. |
| `spy_put_call_ratio` | CBOE | 1 day | Daily | Sentiment extreme. |
| `sector_beta_dispersion` | Custom (11 GICS) | 1 week | Weekly | Friday close → Monday available. |
| `macro_regime_id` | GMM (3 vars) | 1 day | Daily | 4 states; cross with price regime. |
| `price_macro_regime_id` | Combined (3×4) | 1 day | Daily | 12 states; categorical encoding. |
| `downside_beta_60d` | Custom | 1 day | Daily | Replace `beta_90d` or add alongside. |

**Total features after expansion: ~27** (15 current + 12 new - 1 replaced). All macro features **must** be computed with 1-day lag and aligned to equity trading calendar (skip weekends/holidays).

---

## 7. Immediate Blockers for Next Training Run

1. **No live macro data verified** (Gate 1) — Data Eng must timestamp Dec 2026 levels for all Section 1 indicators.
2. **No purged CV infrastructure** (Gate 3) — `mlfinlab` not yet integrated; current split leaks.
3. **Feature names unmapped** — `f_0`–`f_14` in `train_metrics.json` don't match `FEATURE_COLUMNS`. Cannot audit SHAP or drift.
4. **Vol-scaled target not implemented** — Current threshold 1.25% mismatched to regime.
5. **Macro pipeline not built** — Zero of 10 proposed macro features exist in code.
6. **Downside beta not calculated** — Quant must deliver for all 27 symbols (Day 2).
7. **Bear-regime entry rules not coded** — Requires MD sign-off before paper trading.

---

## 8. Recommended Sequence (Next 5 Days)

| Day | Owner | Deliverable | Gate |
|-----|-------|-------------|------|
| 1 | Data Eng | Live macro data pull (FRED, Treasury, BLS, CBOE) with timestamps; SPY/200-DMA percentile calc script | 1 |
| 2 | Quant | Downside beta (60d/180d) for DEFAULT_SYMBOLS; SPY spread percentile table 2019–2026 | 1, 2 |
| 3 | Data Eng | Macro feature pipeline (1-day lag, equity calendar aligned); vol-scaled target function | 2 |
| 3 | ML Eng | 3-class labeling + PurgedKFold CV wrapper; feature name mapping (`f_i` → real names) | 3 |
| 4 | ML Eng | Purged 5-fold CV on expanded features (target AUC > 0.60) | 3, 5 |
| 4 | PM | Regime-aware position sizing rules (price × macro regime, sector caps) | 4 |
| 5 | All | Checkpoint: Data/Quant sign-off on live data; ML Eng presents CV results; MD go/no-go for paper trade | 1,3,5,6 |

---

## 9. Plain-English Summary for the Team

> **We cannot retrain the model until we fix the foundation.**  
> 
> 1. **The model is flying blind on macro.** It only sees price/volume, but the regime is now driven by real yields, the yield curve, credit spreads, and the dollar. We need to pipe live FRED/CBOE data with a **one-day lag** — no exceptions.
> 
> 2. **Our "bull market" label is meaningless.** SPY has been 4–7% above its 200-day average for months. We must switch to **rolling percentiles** (top 20% = bull) and add a **macro regime** from a simple GMM on three variables.
> 
> 3. **The 1.25% profit target is too aggressive for today's low volatility.** We'll scale it to 0.75× the 20-day realized vol (capped 1.5%, floored 0.5%) and move to **three classes** (up/flat/down) so the model learns downside protection too.
> 
> 4. **Our validation is leaking.** Overlapping 2-day targets mean training and validation sets share future returns. We're switching to **purged cross-validation with a 5-day embargo** — no more simple chronological splits.
> 
> 5. **We don't even know which features matter.** The training metrics show `f_0` through `f_14`. We must map those to real names **now** so SHAP can tell us what's driving predictions.
> 
> 6. **Beta is broken for our universe.** Half the names now run 0.9–1.0 on a 90-day window. We're moving to **60-day downside beta** (only when SPY falls) with a 0.80 cap.
> 
> **Nothing goes to paper trading until:** live macro data is verified, purged CV beats 0.60 AUC, and the MD signs off on bear-regime entry rules. The next checkpoint is **end of Day 5**.

---

## 10. Items Not Found in Repo Context (Require Clarification)

- **Feature name mapping** (`f_0`–`f_14` → `FEATURE_COLUMNS`) — not in any provided file.
- **Feature engineering code** (how `dist_sma_20`, `z_score_20`, `adf_pvalue_60d`, etc. are computed) — not provided; must audit for lookahead (e.g., `adf_pvalue_60d` uses 60-day window — is it fit on `t-60:t` or `t-59:t+1`?).
- **Data ingestion pipeline** (how raw OHLCV from Alpaca aligns with macro dates) — not provided.
- **Current regime calculation logic** (how `market_regime_id` is derived from `BULL_SPREAD_200`, `BEAR_DRAWDOWN_252`, etc.) — not in config; likely in separate module.
- **Stop-loss hit analysis** (frequency, subsequent rebound) — required before ATR trailing stop discussion.

**Request:** Please provide the feature engineering module, regime calculation code, and data alignment logic for a complete lookahead audit.

## 5. Model & Champion/Challenger Report
### Metrics Available in Repository Context
| Metric | Value | Source |
|--------|-------|--------|
| `val_roc_auc` | 0.574374446434821 | `models/candidate/train_metrics.json` |
| `val_log_loss` | 0.5515570106518629 | `models/candidate/train_metrics.json` |
| `train_samples` | 24,316 | `models/candidate/train_metrics.json` |
| `val_samples` | 5,225 | `models/candidate/train_metrics.json` |
| `feature_names` | `f_0` through `f_14` | `models/candidate/train_metrics.json` |

### Promotion Gate Comparison
| Gate | Required | Found in Repo? | Value |
|------|----------|----------------|-------|
| `min_challenger_win_rate` | 0.52 (52%) | **Not found in repo context** | - |
| `min_challenger_expectancy` | 0.0015 (+0.15% net expected move/trade) | **Not found in repo context** | - |
| `max_allowed_drawdown` | 0.08 (8%) | **Not found in repo context** | - |

### Evaluation Against Gates
- The repository contains **only AUC and log loss** metrics. No win rate, expectancy, or drawdown figures are present.
- `val_roc_auc` = 0.574 is near-random (0.5 = no skill). In financial ML, actionable models typically target val AUC > 0.60–0.65, especially after purged CV and regime-aware features.
- Without win rate, expectancy, or drawdown data, **none of the three promotion gates can be validated** against the current candidate.
- The feature names `f_0`–`f_14` are generic and do not map to the clean, macro-inclusive feature set recommended in the economic briefing (see Data & Feature Engineering Review). This further prevents any reliable interpretation of model edge or risk.

### Recommendation: **HOLD**
**Plain English:**  
The candidate model's validation AUC is 0.574 – essentially a coin flip. The promotion gates require a win rate of at least 52%, a positive expectancy of +0.15% per trade, and drawdown kept under 8%, but **none of those metrics exist in the repository**. Until win rate, expectancy, and drawdown are properly tracked (using purged cross-validation, vol-scaled 3-class targets, and the macro-rich clean feature set outlined in the briefing), the model cannot be promoted. **Hold** and complete the 5-day action checklist (live macro data, purged CV, feature mapping, downside beta, etc.) before any capital allocation consideration.

### Not Found in Repo Context
- Challenger win rate
- Challenger expectancy  
- Drawdown figures (in-sample or out-of-sample)
- Mapping of `f_0`–`f_14` to real feature names
- Any trade-level PnL, win/loss, or expectancy calculations

## 6. Risk & Execution Guardrail Review
**Risk Determination: NO LIVE CAPITAL ALLOCATION — HOLD**

The candidate model remains on **HOLD** (val ROC AUC 0.574; promotion gates unverified). The live risk rules in `config/strategy_config.py` are misaligned with the December 2026 macro regime described in the economic briefing. Capital preservation and human approval gates are treated as non-negotiable; below is the parameter-by-parameter review, flagged safety risks, and required approvals.

---

### 1. Repository-Grounded Parameter Review

| Parameter | Current Value (Repo) | Economic Briefing Conflict | Risk Assessment |
|-----------|----------------------|----------------------------|-----------------|
| `target_profit_min` / `target_profit_max` | 1.0% / 1.5% | Briefing §2: 1.25% in 2 days ≈ 1.25σ in current low-vol regime (VIX 14–18, SPY 20d realized vol ~10%). Model AUC 0.574 indicates target is too aggressive for current noise. | **High.** Fixed targets increase probability of time decay without exit. |
| `max_auto_hold_hours` | 48 hours | Briefing §4C: Target horizon is `FORWARD_DAYS = 2`. Consistent, but config defines no auto-action at 48h if target/stop not hit. | **Critical.** Unmanaged gap between 48h and 7-day human review. |
| `stop_loss_pct` | 1.5% hard | Briefing §2: ~2.4σ given current vol; reasonable but prone to intraday whipsaws in low-liquidity names (DUK, SO). No trailing profit protection. | **Medium.** Premature stop-outs; no gain-locking mechanism. |
| `human_review_hold_days` | 7 days | Briefing §3: 7 days is too long as sole human control for a fast-turnover, low-margin strategy in a fragile bull regime. | **Critical.** Capital exposed up to 7 days without mandatory human review if regime shifts. |
| `allowed_entry_regimes` | [1, 2] (neutral, bull) | Briefing §2: Fixed SPY/200-DMA thresholds (+2% / –2%) are stale; SPY is +4% to +7% above 200-DMA. Excludes bear-market rallies where low-beta defensives outperform. | **High.** Model may be long-only into a regime rollover; no de-risking trigger. |
| `max_beta` / `BETA_WINDOW` | 0.85 / 90d | Briefing §2: Beta compression; core holdings (BRK.B, WM) now 0.9–1.0. 90d window may understate downside risk. | **Medium.** Portfolio may hold names with higher actual downside beta than allowed. |
| `max_positions` / `max_position_weight` | 8 / 12% | Briefing §4D: No sector cap; no dynamic weight reduction when SPY extended above 200-DMA. | **High.** Theoretical concentration up to 96%; sector crowding (utilities/staples) unconstrained. |
| `min_entry_probability` | 0.56 | Model Evaluation: val AUC 0.574 is near-random. Probability threshold is not meaningful without calibration. | **Critical.** Entries effectively taken on noise. |
| `max_allowed_drawdown` | 0.08 (8%) | Declarative only. No enforcement mechanism, circuit breaker, or kill-switch found in repo context. | **Critical.** Drawdown limit is not operational. |

---

### 2. Safety Risks Flagged

#### Critical
1. **Unmanaged 48h–7d gap.** `max_auto_hold_hours` is 48, but `human_review_hold_days` is 7. If neither profit target nor stop is hit within 48 hours, the position sits unmanaged for up to ~168 hours. In a regime where fiscal deficit >6% of GDP could trigger a rapid shift, this is a capital preservation breach.
2. **Entry probability on an uncalibrated model.** `min_entry_probability` = 0.56 against a model with val AUC 0.574. No win rate, expectancy, or drawdown metrics exist in the repo to validate this threshold.
3. **Drawdown guard unenforced.** `max_allowed_drawdown` = 0.08 exists in `StrategyConfig`, but no automated circuit breaker, kill-switch, or position-halting logic is found in the repository context.
4. **Static regime filter.** `allowed_entry_regimes` = [1, 2] with fixed SPY/200-DMA thresholds. The briefing notes the “bull” label is trivial in the current environment and excludes bear-market rallies where low-beta names historically offer the best entries.

#### High
5. **Fixed profit targets in compressed volatility.** A fixed 1.0%–1.5% target does not scale with realized vol. Briefing recommends a vol-scaled target (e.g., 0.75 × 20d realized vol, floored 0.5%, capped 1.5%).
6. **No sector concentration limit.** `max_position_weight` = 12% with 8 positions allows heavy sector crowding (currently 3 utilities, 3 staples, 2 energy, etc.). Briefing recommends max 2 positions per GICS sector.
7. **Hard stop without trailing protection.** A 1.5% hard stop offers no mechanism to lock gains once a position moves into profit. Briefing suggests an ATR-based trailing stop to reduce whipsaw exits in low-liquidity names.

#### Medium
8. **Beta window mismatch.** 90-day beta in a beta-compressed regime may misclassify risk. Briefing recommends downside beta (60d or 180d) with `max_downside_beta` = 0.80.
9. **No pre-trade human approval gate.** The only explicit human gate is the 7-day sell review. There is no pre-entry human approval requirement in `config/strategy_config.py`.

---

### 3. Required Human Approvals (Non-Negotiable)

Until the model passes promotion gates and risk parameters are updated, the following approvals are mandatory:

| Action | Required Approval | Condition |
|--------|-------------------|-----------|
| **Any new position entry** | Portfolio Manager + Risk Specialist | Model is on HOLD. No auto-entry permitted until val AUC > 0.60, win rate ≥ 0.52, expectancy ≥ 0.0015, and drawdown ≤ 0.08 are verified. |
| **Hold beyond 48 hours** | Human sign-off | Position must be reviewed at 48 hours; cannot auto-hold to 7 days without documented approval. |
| **Entry in regime 0 (bear)** | Portfolio Manager | Only if regime engine is updated to allow bear entries; then max weight 0.06, stop 1.0%, min probability 0.60 per briefing §4A. |
| **Single position > 10% weight** | Risk Committee | `max_position_weight` is 12%; any approach above 10% requires explicit sign-off. |
| **Stop-loss breach in low-liquidity name** | Same-day human review | Names such as DUK, SO flagged by briefing for whipsaw risk. |
| **Drawdown breach of 8%** | Risk Committee + Portfolio Manager | Automated halt recommended; manual reset requires documented root-cause analysis. |
| **Regime re-classification** | Daily human verification | SPY/200-DMA spread must be recalculated daily with live data; fixed thresholds are not trusted. |

---

### 4. Immediate Risk Actions (Aligned to 5-Day Checklist)

1. **Verify live macro data** (FRED, Treasury, BLS, CBOE) before any config change. Section 1 figures are illustrative estimates only.
2. **Recompute SPY/200-DMA spread percentiles (2019–2026)** and replace fixed `BULL_SPREAD_200` / `BEAR_SPREAD_200` with rolling percentile thresholds.
3. **Implement a 48-hour forced review** so no position exceeds `max_auto_hold_hours` without human sign-off.
4. **Add sector concentration cap** (max 2 per GICS) and dynamic weight reduction when SPY is extended above 200-DMA.
5. **Deploy purged/embargoed cross-validation** and vol-scaled 3-class target before re-evaluating promotion gates.
6. **Build automated drawdown circuit breaker** for the 8% limit; currently not found in repo context.

---

### 5. Not Found in Repo Context

The following items were explicitly requested or implied by the briefing but are **not found in repo context**:

- Enforcement mechanism for `max_allowed_drawdown` (0.08)
- Pre-trade human approval gate for entries
- ATR-based trailing stop parameters
- Vol-scaled target implementation
- Sector concentration limits (max 2 per GICS)
- Downside beta calculation (`max_downside_beta`)
- Purged/embargoed cross-validation (`mlfinlab` or equivalent)
- Live market data feed for daily regime verification
- Trade-level PnL, win rate, expectancy, or drawdown tracking
- Mapping of `f_0`–`f_14` to real feature names

**Bottom line:** The existing risk architecture relies on static thresholds that the economic briefing identifies as stale. No new capital should be allocated until the 48-hour human review gate is activated, the drawdown limit is enforced, and the model passes promotion gates with regime-aware, macro-enriched features.
