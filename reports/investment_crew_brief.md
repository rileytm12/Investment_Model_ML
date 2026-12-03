# Investment_Model_ML — Crew Briefing (2026-12-03)

## 1. Portfolio Briefing
**Investment_Model_ML – Portfolio Briefing & Action Summary**  
*Project Date: 2026-12-03 | Prepared by: Reporting & Portfolio Briefing Specialist*  
*⚠️ Verification Disclaimer: All macro figures, regime readings, and beta values below are **unverified**. The project date (2026-12-03) has no live market data in this snapshot. Check every reading against a live terminal (FRED, Bloomberg, Refinitiv) before any allocation or deployment decision. Code constants from the repo snapshot are safe to treat as repo facts.*

---

### 1. Key Metrics at a Glance (Repo Facts)
| Category | Value | Source |
|---|---|---|
| **Strategy** | Target 1.0%–1.5% over 48h; stop-loss 1.5%; max auto-hold 48h; human review at 7d; max beta 0.85; max 8 positions; 12% weight; min entry prob 0.56; regimes neutral/bull only | `config/strategy_config.py` |
| **Model** | val ROC AUC ≈ 0.574; val log loss ≈ 0.552; 24,316 train / 5,225 val samples; target “rebound” 1.25% over 2 days | `models/candidate/train_metrics.json` |
| **Champion Gates** | min win rate 0.52; min expectancy +0.15%/trade; max drawdown 8% | `config/strategy_config.py` |
| **Feature Set** | 15 columns (includes `market_regime_id`; lacks `spy_mom_60` and key macro features) | `src/ml_pipeline/config.py` |

---

### 2. Blocking Defects (Must Fix Before Any Live Trading)
| # | Defect | Why It Blocks | Required Fix |
|---|---|---|---|
| **1** | **Risk/reward symmetry broken** – target max 1.5% = stop-loss 1.5% → best outcome = max loss. No positive expectancy possible unless win rate >55%, but gate only requires 52%. | **Critical** – strategy has zero edge per trade. | **Choose one:** (a) tighten stop to 0.5–0.75% (keep 1–1.5% target), **or** (b) widen target band to 2.0–4.0% (keep 1.5% stop). Re-derive `min_challenger_expectancy` from new payoff. |
| **2** | **Target definition mismatch** – model predicts point 1.25%; strategy entry requires probability of hitting band [1.0%, 1.5%] within 48h. | **High** – model cannot produce band-hit probabilities; `min_entry_probability=0.56` is uncalibrated. | **Pick one convention** and retrain: (A) train model to predict band‑membership, **or** (B) keep 1.25% point and calibrate `min_entry_probability` to empirical band‑hit rate. |
| **3** | **Symbol universe violates beta cap** – `DEFAULT_SYMBOLS` includes MSFT, AAPL (typically β > 0.85) but `max_beta=0.85`. No beta values in repo context. | **High** – strategy claims “low‑beta” but may hold higher‑beta names, inflating drawdown risk. | **Compute `beta_90d` for every symbol.** Either filter to `beta ≤ 0.85` or raise the cap with documented rationale. |
| **4** | **Regime leakage risk** – `market_regime_id` in `FEATURE_COLUMNS` while `allowed_entry_regimes=[1,2]` gates entries. If regime uses same‑period data, model peeks forward. | **High** – inflates apparent model edge. | **Compute regime from `t‑1` only** (prior close). Drop `market_regime_id` from features if gating is strict; otherwise enforce strict `t‑1` computation. |
| **5** | **Hold/exit rule ambiguity** – `max_auto_hold_hours=48` vs `human_review_hold_days=7` with no combined rule. | **Critical** – undefined behavior risks uncontrolled overnight/weekend exposure, missed stops, unauthorized holds. | **Write one explicit rule:** e.g., “Auto‑close at next market open if target not hit within 48h. If position held ≥7 calendar days, **any** sale requires written human approval with documented rationale.” |
| **6** | **Weak model edge** – val ROC AUC ≈ 0.574 (barely above random 0.5). Current thresholds (0.56 prob, 52% win, +0.15% expectancy) are uncalibrated. | **High** – thresholds carried from assumed stronger model; will not hold with this AUC. | **Recalibrate all thresholds on out‑of‑sample data** after fixing defects 1–5. Expect tightening (e.g., min prob may need to rise above 0.56). |
| **7** | **Missing features** – `spy_mom_60` (referenced in regime thresholds) absent; real yield, Fed funds, CPI YoY, HY spread, VIX, market breadth also missing. | **Medium/High** – model lacks key macro drivers of low‑beta stock returns and regime shifts. | **Add at minimum `spy_mom_60`**; strongly recommend adding real yield, Fed funds, CPI, HY OAS, VIX, breadth for regime‑aware positioning. |

---

### 3. Priority‑Ordered Action Plan (Challenger‑Run Testable Items)
| Order | Fix / Update | What to Test | Why It Matters |
|---|---|---|---|
| **1** | **Fix risk/reward mismatch** – adjust `stop_loss_pct` or `target_profit_min/max`. | Sweep stops at 0.5%/0.75% with current 1–1.5% targets; OR widen targets to 2–4% with current 1.5% stop. Re‑derive `min_challenger_expectancy`. | Must be done first; with symmetric 1.5%/1.5%, no gate can pass. |
| **2** | **Reconcile target definition** – band [1.0%, 1.5%] vs point 1.25%. | Test Option A: train model to predict band‑membership.<br>Option B: keep 1.25% point and calibrate `min_entry_probability` to empirical band‑hit rate. | Prevents model from optimizing a target the strategy can’t actually use. |
| **3** | **Clean symbol universe by beta** – compute `beta_90d` for every `DEFAULT_SYMBOL`. | Filter to `beta ≤ 0.85` (likely removes MSFT/AAPL) **or** raise `max_beta` with rationale. | Guarantees the low‑beta mandate isn’t silently broken. |
| **4** | **Add missing features** – at minimum `spy_mom_60`; ideally real yield, Fed funds, CPI YoY, HY spread, VIX, market breadth. | Run quick feature‑importance check on current model; verify regime thresholds align. | Closes the gap between regime constants and actual feature inputs. |
| **5** | **Clarify hold/exit rule** – combine 48h auto / 7d human into one rule. | Back‑test auto‑close logic; flag 7‑day holds for manual review queue. | Removes ambiguity; enables reliable back‑testing. |
| **6** | **Fix regime leakage** – compute regime from `t‑1` only; decide if `market_regime_id` stays in features or is dropped. | Validate that gating uses prior‑day data only; re‑run entry‑regime hit rates. | Eliminates look‑ahead bias. |
| **7** | **Recalibrate all thresholds** – `min_entry_probability`, `min_challenger_win_rate`, `min_challenger_expectancy`, `max_allowed_drawdown`. | Run out‑of‑sample validation on updated features/universe. Expect shifts (e.g., min prob may rise above 0.56 given AUC≈0.574). | Thresholds must be data‑driven, not carried forward from stronger‑model assumptions. |

**Suggested test order:** (1) fix risk/reward & reconcile target; (2) clean symbol universe by beta; (3) add `spy_mom_60` + macro features; (4) clarify hold/exit rule; (5) fix regime leakage; (6) recalibrate all thresholds; (7) back‑test champion criteria (win rate ≥52%, expectancy ≥+0.15%/trade, drawdown ≤8%).

---

### 4. Human Approval Gates (Non‑Negotiable)
| Gate | Current State | Required Action Before Approval |
|---|---|---|
| **Pre‑trade entry** | `min_entry_probability = 0.56` (uncalibrated) | **Block:** No live entry until model recalibrated and probability threshold validated on OOS data. |
| **Position sizing** | `max_position_weight = 12%`, `max_positions = 8` | **Verify:** Confirm beta‑filtered universe respects 12%/name and 8‑name cap. |
| **Stop‑loss execution** | `stop_loss_pct = 1.5%` (symmetric with target) | **Block:** Must fix risk/reward (Item 1 above) before any stop can be meaningful. |
| **48‑hour auto‑exit** | `max_auto_hold_hours = 48` (ambiguous) | **Block:** Must codify explicit auto‑close rule (Item 5 above). |
| **7‑day human sell approval** | `human_review_hold_days = 7` (ambiguous trigger) | **Block:** Must define exact trigger and approval workflow (Item 5 above). |
| **Regime gate** | `allowed_entry_regimes = [1, 2]` (bear excluded) | **Verify live:** Check current SPY regime against `BULL_SPREAD_200`, `BEAR_SPREAD_200`, `BEAR_DRAWDOWN_252`, `BULL_MOM_60` **today**. If bear → **strategy flat, no entries**. |
| **Champion promotion** | Win rate ≥ 0.52, expectancy ≥ +0.15%, DD ≤ 8% | **Block:** No promotion until OOS validation with fixed risk/reward and recalibrated thresholds. |

---

### 5. Live Verification Checklist (Execute Before Any Trade)
> *All items below require live data as of 2026-12-03. Do not proceed without confirmation.*

| Check | Source | Threshold / Action |
|---|---|---|
| SPY 200‑day spread | Live SPY data | > +2% → bull; < −2% → bear |
| SPY 252‑day drawdown | Live SPY data | < −10% → bear |
| SPY 60‑day momentum | Live SPY data | > +3% → bull |
| **Current regime ID** | Derived from above | If **bear** → **no entries allowed** |
| `beta_90d` for each `DEFAULT_SYMBOL` | Live price data | All ≤ 0.85? If not → filter or raise cap |
| Fed funds rate | FRED / Bloomberg | Document level |
| 10‑year Treasury yield | Live | Document level |
| 2y/10y spread | Live | Document level |
| CPI YoY / Core CPI | BLS | Document level |
| HY OAS / BBB spread | Bloomberg / FRED | Document level |
| VIX spot & term structure | Live | Document level |
| Market breadth (advancers/decliners) | Live | Document level |

---

### 6. Plain‑English Summary & Next Steps
- **Fix the math first.** The strategy currently risks exactly what it can gain (1.5% vs 1.5%). That’s a break‑even gamble, not an edge. **Choose one:** either tighten the stop to 0.5–0.75% (with the 1–1.5% target), **or** widen the target band to 2–4% (with the 1.5% stop). This changes everything else (win‑rate needs, expectancy thresholds).
- **Clarify what the model predicts.** Does it predict “will SPY move 1–1.5% in 2 days?” or “will it move exactly 1.25%?” Pick one and make the entry rule match. This stops the model from optimizing a target the strategy can’t actually use.
- **Check the symbol list.** Compute each stock’s 90‑day beta. If it’s above 0.85, kick it out (or raise the cap). We’re a low‑beta strategy; including high‑beta names defeats the purpose and blows drawdown risk.
- **Add the missing macro features.** The model has no 60‑day SPY momentum (which the regime thresholds explicitly use), and no real yields, inflation, credit spreads, or VIX. **Add at minimum `spy_mom_60`** first; ideally add the full macro suite if you want regime‑aware predictions.
- **Decide the bear‑regime rule once and for all.** If the market turns defensive (bear regime), do we stay flat, or allow low‑beta defensive longs? This is a policy choice, not a code bug. Decide, document it, and make sure the regime calculation uses *past* data only (no peeking forward).
- **Re‑calibrate entry thresholds using real data.** The model’s AUC is 0.574—basically a coin flip. After we fix the risk/reward, target definition, symbol universe, and add features, we’ll run the numbers and set the minimum win‑rate, expectancy, and entry probability based on what the model *actually* delivers, not what we hoped for.
- **Write one clear hold/exit rule.** Combine the 48‑hour auto‑close and the 7‑day human‑review requirement. Example: “Auto‑close if target not hit within 48h; if position held at 7 calendar days, any sale requires human approval with documented rationale.” Back‑test it.
- **Live data check is mandatory before deployment.** Fed funds, Treasury yields, SPY spreads, CPI, HY credit spreads, and current beta values all need to be verified against a live terminal. None of that exists in the repo snapshot.

**Bottom line:**  
- **Challenger runs** handle: risk/reward fix, target reconciliation, beta filtering, feature addition (`spy_mom_60`), hold‑rule clarification, threshold recalibration.  
- **Human approval** is required for: bear‑regime gating policy, live beta verification, regime threshold updates, and final model deployment.

**Next concrete step:**  
I can generate a config diff that updates `stop_loss_pct`, reconciles the target definition, and adds `spy_mom_60` to the feature list—ready for a PR. Just confirm which risk/reward convention you want to test first (tighter stop with current target, or wider target with current stop), and I’ll output the exact old‑to‑new values.

## 2. Updated Economic Principles
**Subject: Economic & Regime Review for Investment_Model_ML (project date 2026-12-03)**

**0. Verification disclaimer — read first.**  
The project date is **2026-12-03**. I do **not** have live market data for that date, so I cannot verify current macro readings (Fed funds rate, Treasury yields, inflation, credit spreads, SPY’s current regime). **Treat every macro figure below as unverified and check it against a live source before use.** The code constants quoted are from the repository snapshot and are safe to treat as repo facts.

---

**1. What the repo actually specifies (code constants, from the snapshot)**

- **Strategy** (`config/strategy_config.py`): target profit 1.0%–1.5% over 48h; stop-loss 1.5%; max auto-hold 48h; human review required before selling at 7 days; max beta 0.85; max 8 positions; max position weight 12%; min entry probability 0.56; allowed entry regimes = [neutral, bull] (bear is excluded).
- **Champion/challenger**: min challenger win rate 0.52; min challenger expectancy +0.15% net per trade; max allowed drawdown 8%.
- **Model config** (`src/ml_pipeline/config.py`): 2-day forward horizon; target “rebound” threshold 1.25%; regime thresholds (backward-looking on SPY): bull if 200-day spread > 2%, bear if spread < −2% or 252-day drawdown < −10%, bull if 60-day momentum > 3%; chronological splits 70/15/15; 15 feature columns; target column = `target_rebound`.
- **Model metrics** (`models/candidate/train_metrics.json`): val ROC AUC ≈ 0.574, val log loss ≈ 0.552, train samples 24,316, val samples 5,225.

---

**2. Outdated assumptions / inconsistencies in the repo (code-level, no live data needed)**

1. **Broken risk/reward symmetry.**  
   Target max = 1.5% and stop-loss = 1.5%. The best possible outcome exactly equals the max loss. For a low-margin, fast-turnover strategy you need reward > risk. Also, `min_challenger_expectancy = +0.15%` is inconsistent with a 1.5% max reward vs 1.5% max loss unless win rates are extreme.  
   **Plain English:** either widen the target band (e.g., 2%–4%) or tighten the stop (e.g., 0.5%–0.75%).

2. **Confusing hold windows.**  
   `max_auto_hold_hours = 48` vs `human_review_hold_days = 7`. The code does not say whether a position is auto-closed at 48h if no target is hit, or whether a position can live to 7 days and only then needs human approval to sell.  
   **Plain English:** define one clear rule, e.g., “auto-close if target not hit within 48h; if still held at 7 days, any sale requires human approval.”

3. **Symbol universe vs `max_beta`.**  
   `DEFAULT_SYMBOLS` includes MSFT, AAPL (typically higher beta) but `max_beta = 0.85`. Either filter the symbol list by actual `beta_90d <= max_beta`, or raise `max_beta` to include the intended set. Also, “low-beta” is not the same as “low-vol”: utilities/staples are low-beta but rate-sensitive.

4. **Regime gating vs regime leakage.**  
   `allowed_entry_regimes = [1, 2]` forbids bear entries. If the macro regime is bear, the strategy is flat. Also, `market_regime_id` is in `FEATURE_COLUMNS` while the regime is used to gate entries — this can leak information if the regime is computed from the same period as the target.  
   **Plain English:** decide whether you want defensive longs in a bear regime; if yes, allow regime 0. Compute the regime strictly from past data (e.g., regime as of the day before the prediction window), and consider dropping `market_regime_id` from features if gating is strict.

5. **Model target vs strategy target band mismatch.**  
   Model target: rebound threshold 1.25% over 2 days. Strategy target band: 1.0%–1.5% within 48h. 1.25% sits inside the band, but the model treats it as a single point, while the entry rule asks for the probability of hitting the whole band.  
   **Plain English:** pick one convention. Option A: keep the strategy band [1.0%, 1.5%] and train the model to predict band membership. Option B: keep the point 1.25% and recalibrate `min_entry_probability` to match empirical band-hit rates.

6. **Stale regime thresholds.**  
   `BULL_SPREAD_200 = 0.02`, `BEAR_SPREAD_200 = -0.02`, `BEAR_DRAWDOWN_252 = -0.10`, `BULL_MOM_60 = 0.03` are backward-looking constants. They need to be recalibrated to current SPY data (live verification required).

7. **Missing macro/market features.**  
   The feature list has `spy_spread_200`, `spy_vol_20d`, `beta_90d`, etc., but lacks: 60-day momentum of SPY (`spy_mom_60`, which matches `BULL_MOM_60`), real yields, Fed funds rate, inflation (CPI YoY), credit spreads (e.g., HY OAS), VIX, and market breadth (advancers/decliners).

8. **Weak model + uncalibrated thresholds.**  
   Val ROC AUC ≈ 0.574 is barely better than random (0.5). `min_entry_probability = 0.56` and champion thresholds (win rate 0.52, expectancy +0.15%) are therefore likely too permissive / uncalibrated.  
   **Plain English:** the model may not have enough edge to justify the current entry and promotion thresholds.

---

**3. How rates, inflation, and market trends affect low-beta large-cap stocks and SPY — principles (macro figures need live verification)**

- **Low-beta large-cap stocks** (staples, utilities, consumer staples, some healthcare in the `DEFAULT_SYMBOLS`): their returns are driven mostly by cash flows and discount rates. In a **rising-rate** environment, higher discount rates compress valuations and tend to pressure them. In a **falling-rate** environment, they can become more attractive. Their lower beta reduces short-term rate sensitivity, but they are **not immune** (e.g., utilities are very rate-sensitive).
- **Inflation**: persistent inflation tends to keep rates higher for longer, which compresses equity multiples across the board and can favor real assets. Low-beta stocks with strong pricing power may be more resilient, but margins can be squeezed if input costs rise.
- **SPY regime**: the repo defines the regime from backward-looking SPY features (200-day spread, 252-day drawdown, 60-day momentum). A “bear” regime (spread < −2% or drawdown < −10%) would historically favor low-beta/defensive stocks for capital preservation, but the current config **forbids entries in bear**. If the current regime is bear (verify), the strategy would be flat.
- **Updated principle for this project**: because the strategy is low-beta, fast-turnover, and target-only 1%–1.5%, it should be judged on whether that small edge is real after fixing the risk/reward mismatch. The macro regime should only change the **universe and gating**, not the core target/exit logic, unless you deliberately want defensive exposure in bear.

**Verification checklist (live data needed)**  
Check current: Fed funds rate; 10-year Treasury yield; 2y/10y spread; CPI YoY; core CPI; HY credit spread; SPY 200-day spread; SPY 252-day drawdown; SPY 60-day momentum; `beta_90d` for each symbol in `DEFAULT_SYMBOLS`.

---

**4. Parameter / feature updates to test next (plain English)**

1. **Fix the risk/reward mismatch.**  
   Change either `target_profit_max` or `stop_loss_pct`. Suggested tests: (a) set `stop_loss_pct = 0.005` or `0.0075` (tighter stop) with the current 1%–1.5% target, or (b) widen the target band to e.g. `target_profit_min = 0.02`, `target_profit_max = 0.04`. Then re-derive `min_challenger_expectancy`.

2. **Reconcile the target definition.**  
   Choose one: keep the strategy band [1.0%, 1.5%] over 2 days and make the model predict band membership, or keep the point 1.25% and recalibrate `min_entry_probability` to the empirical hit rate of the band.

3. **Clean the symbol universe.**  
   Compute `beta_90d` for every symbol in `DEFAULT_SYMBOLS`. Either filter to `beta <= max_beta` (0.85) or raise `max_beta` to match the intended low-beta set. Remove MSFT/AAPL if they exceed the cap.

4. **Decide bear-regime policy and remove leakage.**  
   If you want defensive exposure in a bear regime, set `allowed_entry_regimes = [0, 1, 2]`. Ensure the regime used for gating is computed strictly from past data, and drop `market_regime_id` from features if gating is strict.

5. **Add missing features.**  
   Add: `spy_mom_60`, real yield (10y TIPS or 10y nominal), Fed funds rate, inflation YoY (CPI), credit spread (HY OAS or BBB), VIX, and market breadth (advancers/decliners). Keep the existing 15 features unless you drop some.

6. **Clarify the hold/exit rule.**  
   Write an explicit rule that combines `max_auto_hold_hours = 48` and `human_review_hold_days = 7`. Example: auto-close if no target within 48h; if still held at 7 days, any sale requires human approval.

7. **Recalibrate thresholds after the above changes.**  
   Re-estimate `min_entry_probability`, `min_challenger_win_rate`, `min_challenger_expectancy`, and `max_allowed_drawdown` on out-of-sample data. Given the weak current model (val ROC AUC ≈ 0.574), expect these to move.

**Suggested test order:** (1) fix risk/reward and target reconciliation; (2) clean the symbol universe; (3) add the missing features; (4) decide bear-regime gating; (5) recalibrate all thresholds; (6) re-check regime thresholds against live SPY data.

If you want, I can turn this into a concrete config diff (old → new values) once you confirm the live macro regime and the chosen risk/reward convention.

## 3. Managing Director Action Plan
**0. Verification Disclaimer (read first)**  
Project date: **2026-12-03**. I do not have live market data for that date. Treat every macro figure, regime reading, and beta value below as **unverified**. Check all live readings (Fed funds, Treasury yields, SPY spreads, credit CPI, etc.) against a real‑time terminal before using them for allocation or deployment decisions. The code constants quoted are safe repo facts.

---

### 1. Action Plan – Challenger‑Run Testable Items  
*These can be implemented and back‑tested using the existing repo snapshots. No live macro data is required to start, but results must be re‑validated once live data is attached.*

| # | Fix / Update | What to Test | Why It Matters |
|---|-------------|--------------|----------------|
| 1 | **Fix risk/reward mismatch**<br>`stop_loss_pct` vs `target_profit_min/max` | Sweep stops at 0.5% / 0.75% with current 1.0%–1.5% targets; OR widen targets to 2.0%–4.0% with current 1.5% stop. Re‑derive `min_challenger_expectancy` from empirical win‑rate/distribution. | The current 1.5% target / 1.5% stop gives zero edge. A low‑margin, fast‑turnover strategy needs reward > risk, or a very high win rate (which the model doesn’t have at AUC≈0.574). |
| 2 | **Reconcile target definition**<br>Model point 1.25% vs strategy band [1.0%, 1.5%] | Test Option A: train model to predict band‑membership (hit [1.0%, 1.5%] vs miss).<br>Option B: keep 1.25% point target and calibrate `min_entry_probability` to the empirical band‑hit rate of the 1.0%–1.5% band over 48h. | Prevents the model from optimizing a single point that may never align with the strategy’s actual exit band. |
| 3 | **Clean symbol universe by beta**<br>Filter `DEFAULT_SYMBOLS` by `beta_90d <= max_beta` | Compute 90‑day beta for every symbol in the repo snapshot. Either (a) drop MSFT/AAPL if `beta_90d > 0.85`, or (b) raise `max_beta` to include the intended low‑beta set. Test both universes in the challenger pipeline. | Guarantees the beta constraint isn’t silently broken. Also notes: “low‑beta” ≠ “low‑vol”; utilities/staples may have beta ≤0.85 but are rate‑sensitive. |
| 4 | **Add missing features**<br>Expand from 15 to ~22 features | Add: `spy_mom_60`, real yield (10y nominal – 10y TIPS), Fed funds rate, CPI YoY, HY credit spread (OAS), VIX, market breadth (advancers/decliners). Keep existing 15 unless dropping some. Run a quick feature‑importance check on the current model. | The current feature set lacks the 60‑day momentum column explicitly referenced in regime thresholds, plus key macro drivers of discount rates and risk sentiment. |
| 5 | **Clarify hold/exit rule**<br>Combine `max_auto_hold_hours=48` & `human_review_hold_days=7` | Implement explicit rule: “Auto‑close if target not hit within 48h. If position is still held at 7 calendar days, any sale requires human approval.” Back‑test the auto‑close logic; flag any 7‑day holds for manual review queue. | Removes ambiguity: the code currently has two overlapping windows (48h auto, 7d human). A single clear rule prevents missed exits or unauthorized holds. |
| 6 | **Recalibrate thresholds**<br>`min_entry_probability`, `min_challenger_win_rate`, `min_challenger_expectancy`, `max_allowed_drawdown` | Run out‑of‑sample validation on the current model (val AUC≈0.574). Empirically determine the entry probability cutoff that achieves a viable win rate/expectancy given the new risk/reward and target definition. Expect thresholds to tighten (e.g., min prob may need to rise above 0.56, or champion win‑rate may need to drop toward 0.45 if expectancy improves). | The model’s edge is marginal; thresholds must be data‑driven, not carried forward from a stronger‑model assumption. |

**Challenger‑Run Workflow (order matters):**  
1. Fix risk/reward & reconcile target definition (items 1‑2).  
2. Clean symbol universe by beta (item 3).  
3. Add missing features, keep 15 baseline + new columns (item 4).  
4. Implement clarified hold/exit rule (item 5).  
5. Re‑train / re‑evaluate model on updated features/universe; compute new thresholds (item 6).  
6. Back‑test champion criteria: min win‑rate ≥0.52, min expectancy ≥+0.15% net/trade, max drawdown ≤8%.  

---

### 2. Action Plan – Human‑Approval Required Items  
*These involve live‑data regime verification, strategic policy choices, or capital‑allocation decisions that cannot be auto‑approved by code alone.*

| # | Decision | Live Data Needed | Human Approval Trigger |
|---|----------|------------------|------------------------|
| A | **Bear‑regime gating policy**<br>`allowed_entry_regimes` | Current SPY 200‑day spread, 252‑day drawdown, 60‑day momentum. Verify if regime is bull, neutral, or bear. | If bear: decide (i) keep `allowed_entry_regimes = [1,2]` (strategy flat, no new entries) **or** (ii) change to `[0,1,2]` to allow defensive longs. This is a strategic choice, not a code bug. <br>**Also:** ensure `market_regime_id` used for gating is computed from **past‑day** data only (no look‑ahead leakage). |
| B | **Live beta verification for symbol universe** | Current `beta_90d` for each `DEFAULT_SYMBOL` from a live risk‑engine or Bloomberg/Refinitiv snapshot. | Apply the final beta filter (from item 3 in Challenger section). If any symbol exceeds the cap after live data, approve exclusion or `max_beta` adjustment. |
| C | **Recalibrate regime thresholds against live SPY** | Live SPY 200‑day spread, 252‑day drawdown, 60‑day momentum. Compare to constants: `BULL_SPREAD_200=0.02`, `BEAR_SPREAD_200=-0.02`, `BEAR_DRAWDOWN_252=-0.10`, `BULL_MOM_60=0.03`. | If live SPY regime differs from the repo constants, update the constants **and** re‑run the regime‑gating logic. This is a data‑maintenance task, approved by the quantitative lead. |
| D | **Final model deployment call** | All challenger‑run results (win rate, expectancy, drawdown, regime‑hit rates). | Only after items A‑C are settled and challenger metrics pass the champion gates does a human sign‑off allow the model to move from “candidate” to “active” status. |

---

### 3. Risk & Lookahead Enforcement Checklist  
*Run this before every back‑test cycle and before any live allocation.*

- [ ] **Risk/reward symmetry broken?** → Verified: target > stop, or win rate justified.  
- [ ] **Hold windows conflated?** → Rule written: auto‑close 48h; human approval at 7d.  
- [ ] **Beta cap vs symbol universe?** → All symbols have `beta_90d <= max_beta` (or list approved for exception).  
- [ ] **Regime leakage?** → `market_regime_id` computed from **t‑1** data only; not used as a feature if gating is strict.  
- [ ] **Target definition consistent?** → Model predicts either band‑membership **or** point 1.25%, not both.  
- [ ] **Thresholds calibrated?** → `min_entry_probability`, win‑rate, expectancy, max drawdown all derived from out‑of‑sample validation on the *current* feature set.  
- [ ] **Live macro check completed?** → Fed funds, 10y yield, 2y/10y spread, CPI YoY, HY OAS, SPY spreads/momentum verified against live source.  
- [ ] **Bear‑regime decision recorded?** → Policy (flat vs defensive) documented and approved.  

---

### 4. Plain‑English Summary for the Team  

1. **Fix the math first.** The strategy currently promises a 1.5% gain but risks exactly 1.5%—that’s a break‑even gamble, not an edge. We’ll either tighten the stop to ~0.5‑0.75% or widen the target to 2‑4%. This changes everything else (win‑rate needs, expectancy thresholds).

2. **Clarify the “what” the model predicts.** Does it predict “will SPY move 1‑1.5% in 2 days?” or “will it move exactly 1.25%?” Pick one and make the entry rule match. This stops the model from optimizing a target the strategy can’t actually use.

3. **Clean the symbol list.** Check each stock’s 90‑day beta. If it’s above 0.85, kick it out (or raise the cap). We’re a low‑beta strategy; including high‑beta names defeats the purpose and blows drawdown risk.

4. **Add the macro features we’re missing.** Momentum, real yields, Fed rates, inflation, credit spreads, VIX, breadth. These are the things that move low‑beta stocks and SPY regimes. Without them, the model is flying partly blind.

5. **Decide the bear‑regime rule once, and for all.** If the market turns defensive (bear regime), do we stay flat, or do we allow low‑beta defensive longs? This isn’t a code bug—it’s a policy choice. Decide, document it, and make sure the regime calculation uses *past* data only (no peeking forward).

6. **Re‑calibrate the entry thresholds using real data.** The model’s AUC is 0.574—basically a coin flip. After we fix the risk/reward and add features, we’ll run the numbers and set the minimum win‑rate, expectancy, and entry probability based on what the model *actually* delivers, not what we hoped for.

7. **Test, then approve.** Run the challenger pipeline through items 1‑6. If the metrics clear the champion gates (win‑rate ≥52%, expectancy ≥+0.15%/trade, drawdown ≤8%), *then* a human signs off on moving to live. If not, iterate on the fixes above.

**Bottom line:**  
- **Challenger runs** handle: risk/reward fix, target reconciliation, beta filtering, feature addition, hold‑rule clarification, threshold recalibration.  
- **Human approval** is required for: bear‑regime gating policy, live beta verification, regime threshold updates, and final model deployment.

Let me know which config diff you’d like me to generate first (risk/reward + target reconciliation is the logical start), and I’ll output the old‑to‑new values ready for a repo PR.

## 4. Data & Feature Report
**Repository Context Review & Feature Alignment for `Investment_Model_ML` (Project Date: 2026-12-03)**  
*All code constants below are drawn directly from the provided snapshots and treated as repo facts. Items not present in the snapshots are explicitly noted as "Not found in repo context."*

---

### 1. Quick Context Check – What the Repo Actually Specifies
| Component | Repo Source | Key Values / Observations |
|-----------|-------------|---------------------------|
| **Strategy config** | `config/strategy_config.py` | target_profit_min=1.0%, target_profit_max=1.5%, stop_loss_pct=1.5%, max_beta=0.85, max_positions=8, max_position_weight=0.12, min_entry_probability=0.56, allowed_entry_regimes=[1,2] (neutral/bull), min_challenger_win_rate=0.52, min_challenger_expectancy=+0.15%/trade, max_allowed_drawdown=8% |
| **ML pipeline config** | `src/ml_pipeline/config.py` | LOOKBACK_YEARS=10, FORWARD_DAYS=2, TARGET_RETURN_THRESHOLD=0.0125, SMA_SHORT=20, SMA_MEDIUM=60, SMA_LONG=200, BETA_WINDOW=90, VOLATILITY_WINDOW=20, ADF_WINDOW=60, ADF_STEP=5, BULL_SPREAD_200=0.02, BEAR_SPREAD_200=-0.02, BEAR_DRAWDOWN_252=-0.10, BULL_MOM_60=0.03, TRAIN_RATIO=0.70, VAL_RATIO=0.15, TEST_RATIO=0.15, FEATURE_COLUMNS=[15 named columns], TARGET_COLUMN="target_rebound" |
| **Model training metrics** | `models/candidate/train_metrics.json` | val_roc_auc≈0.574, val_log_loss≈0.552, train_samples=24,316, val_samples=5,225, feature_names=f_0…f_14 |
| **Default symbol universe** | `src/ml_pipeline/config.py` | 36 equities including MSFT, AAPL, BRK.B, etc. |
| **Chronological splits** | `src/ml_pipeline/config.py` | Strictly ordered 70/15/15 (good, no lookahead bias by design) |

**Not found in repo context:**  
- Current live SPY regime (bear/neutral/bull)  
- Actual `beta_90d` for each symbol in `DEFAULT_SYMBOLS`  
- Empirical win-rate, expectancy, or band-hit rates derived from the model  
- Live macro figures (Fed funds, CPI, HY spreads, etc.)  
- Whether `market_regime_id` is computed from `t-1` data or the same period as the target (potential leakage)  

---

### 2. Lookahead Bias / Data Integrity Check
| Potential Issue | Repo Evidence | Risk Level | Plain-English Impact |
|-----------------|---------------|------------|----------------------|
| **Regime leakage** | `market_regime_id` appears in `FEATURE_COLUMNS` while `allowed_entry_regimes` gates entries using backward-looking SPY thresholds (`BULL_SPREAD_200`, `BEAR_DRAWDOWN_252`, `BULL_MOM_60`). If the regime is computed from the same window as the target, the model can “peek” forward. | **High** (if regime uses same-period data) | The model may appear to have more edge than it truly does. Fix: compute regime from **previous day’s** SPY data only, or drop `market_regime_id` from features if gating is strict. |
| **Broken risk/reward symmetry** | `target_profit_max=1.5%` vs `stop_loss_pct=1.5%` (exact mirror). Best outcome = max loss. | **High** | Strategy has zero edge per trade. Any win rate below ~50% yields negative expectancy. Must fix before any threshold calibration. |
| **Target definition mismatch** | Model target: `TARGET_RETURN_THRESHOLD=0.0125` (1.25% point over 2 days). Strategy entry rule: “probability of hitting 1.0%–1.5% within 48h.” 1.25% sits inside the band, but the model optimizes a single point while the strategy asks for a band. | **Medium** | Model may never produce probabilities that align with the strategy’s actual exit band. Reconcile by either (a) training to predict band-membership, or (b) keeping the 1.25% point and calibrating `min_entry_probability` to empirical band-hit rates. |
| **Symbol universe vs beta cap** | `DEFAULT_SYMBOLS` includes MSFT, AAPL (typically beta > 0.85) but `max_beta=0.85`. No filtering logic shown in repo. | **Medium** | Strategy claims “low-beta” but may hold higher-beta names, inflating drawdown risk. Fix: compute `beta_90d` for each symbol and either filter to `beta <= 0.85` or raise the cap. |
| **Stale regime thresholds** | `BULL_SPREAD_200=0.02`, `BEAR_SPREAD_200=-0.02`, `BEAR_DRAWDOWN_252=-0.10`, `BULL_MOM_60=0.03` are hard-coded constants. No live-verification mechanism in repo. | **Medium** (requires live SPY data) | If current SPY regime differs, gating logic (`allowed_entry_regimes=[1,2]`) may be wrong. Must verify against live SPY 200-day spread, 252-day drawdown, 60-day momentum. |
| **Weak model edge** | val ROC AUC ≈ 0.574 (barely above random 0.5). `min_entry_probability=0.56` and champion thresholds (win rate 0.52, expectancy +0.15%) are likely uncalibrated. | **High** | Thresholds carried forward from a stronger-model assumption will produce poor live performance. Must re-calibrate after other fixes. |
| **Conflated hold windows** | `max_auto_hold_hours=48` vs `human_review_hold_days=7`. No explicit rule combining them. | **Medium** | Ambiguity: does auto-close at 48h override the 7-day human rule? Or can positions live to 7 days auto? Fix: write one clear rule (e.g., “auto-close if target not hit within 48h; if still held at 7 calendar days, any sale requires human approval”). |

---

### 3. Feature Alignment – Repo vs. Economic Principles
| Feature | In Repo (`FEATURE_COLUMNS`) | Economic Principle Reference | Gap / Action Needed |
|---------|----------------------------|------------------------------|---------------------|
| `return_1d`, `return_2d` | ✅ Yes | Core forward-horizon returns | OK |
| `volatility_20d` | ✅ Yes | Volatility window=20 | OK |
| `dist_sma_20`, `dist_sma_60`, `dist_sma_200` | ✅ Yes | SMA windows 20/60/200 | OK |
| `z_score_20`, `z_score_60` | ✅ Yes | Standardized price distance | OK |
| `volume_z_20` | ✅ Yes | Volume normalization | OK |
| `beta_90d` | ✅ Yes | BETA_WINDOW=90 | OK, but symbol universe may violate `max_beta=0.85` |
| `rel_strength_20d` | ✅ Yes | Not explicitly weighted in principles, but standard | OK |
| `adf_pvalue_60d` | ✅ Yes | ADF_WINDOW=60 | OK |
| `spy_spread_200` | ✅ Yes | Repo constants `BULL_SPREAD_200`, `BEAR_SPREAD_200` | OK, but thresholds need live SPY verification |
| `spy_vol_20d` | ✅ Yes | VOLATILITY_WINDOW=20 | OK |
| `market_regime_id` | ✅ Yes | **Leakage risk** (see above) | Compute from `t-1` only; consider dropping if gating is strict |
| `spy_mom_60` | ❌ **Not found** | Referenced as `BULL_MOM_60=0.03` in regime thresholds; explicitly called out as missing in principles | **Add** this feature (60-day momentum of SPY) to close the regime-threshold/feature gap |
| Real yield (10y nominal – 10y TIPS) | ❌ **Not found** | Principles list “real yield” as needed for discount-rate sensitivity | **Add** if wanting macro-aware features |
| Fed funds rate | ❌ **Not found** | Principles list as needed | **Add** |
| CPI YoY / core CPI | ❌ **Not found** | Principles list as needed | **Add** |
| HY credit spread (OAS) | ❌ **Not found** | Principles list as needed | **Add** |
| VIX | ❌ **Not found** | Principles list as needed | **Add** |
| Market breadth (advancers/decliners) | ❌ **Not found** | Principles list as needed | **Add** |

**Feature-addition priority (per principles):**  
1. `spy_mom_60` (directly referenced in regime thresholds, currently missing)  
2. Real yield, Fed funds, CPI YoY, HY spread, VIX, market breadth (macro drivers of low-beta stock returns and regime shifts)  

---

### 4. Data Gaps / Fixes Needed Before Training
| Gap | Repo Context | Fix Required | Priority |
|-----|--------------|--------------|----------|
| **Risk/reward symmetry** | `stop_loss_pct=1.5%` = `target_profit_max=1.5%` | Either tighten stop to ~0.5–0.75% (with current 1–1.5% target) **or** widen target band to 2–4% (with current 1.5% stop). Re-derive `min_challenger_expectancy`. | **1** (must fix first; changes everything else) |
| **Target definition** | Model: `TARGET_RETURN_THRESHOLD=0.0125` (point). Strategy: band [1.0%, 1.5%] over 48h. | Choose one convention and make entry rule match. If keeping band, train model to predict band-membership. If keeping point, calibrate `min_entry_probability` to empirical band-hit rate. | **2** |
| **Beta-filtered symbol universe** | `DEFAULT_SYMBOLS` has 36 names; `max_beta=0.85` but no filtering shown. | Compute `beta_90d` for each symbol. Either drop names exceeding 0.85 (e.g., likely MSFT, AAPL) or raise `max_beta`. | **3** |
| **Regime leakage & `market_regime_id`** | Feature listed in `FEATURE_COLUMNS`; gating uses backward-looking SPY thresholds. | Decide: (a) compute regime from **previous day’s** SPY data only, **and** keep feature with strict t-1 computation, **or** (b) drop `market_regime_id` from features if gating is strict and regime is derived from same-period data. | **4** |
| **Stale regime thresholds** | `BULL_SPREAD_200=0.02`, `BEAR_SPREAD_200=-0.02`, `BEAR_DRAWDOWN_252=-0.10`, `BULL_MOM_60=0.03` are hard-coded. | Verify against live SPY: 200-day spread, 252-day drawdown, 60-day momentum. Update constants if live readings differ significantly. | **5** (requires live data; note as “Not found in repo context”) |
| **Missing macro features** | Only 15 features in repo; principles list 7 additional macro features needed. | Add: `spy_mom_60` (immediate), then real yield, Fed funds, CPI YoY, HY spread, VIX, market breadth. Run feature-importance check on current model before/after addition. | **6** |
| **Hold/exit rule clarification** | `max_auto_hold_hours=48` and `human_review_hold_days=7` overlap with no explicit rule. | Write single clear rule: e.g., “Auto-close if target not hit within 48h. If position is still held at 7 calendar days, any sale requires human approval.” Back-test auto-close logic; flag 7-day holds for manual queue. | **7** |
| **Threshold recalibration** | `min_entry_probability=0.56`, `min_challenger_win_rate=0.52`, `min_challenger_expectancy=+0.15%`, `max_allowed_drawdown=8%` carried from assumed stronger model. | After fixing risk/reward, target definition, symbol universe, and adding features, re-estimate all thresholds on out-of-sample validation. Expect them to shift (e.g., min prob may need to rise above 0.56 given AUC≈0.574). | **8** |
| **Live macro verification** | No live data in repo. | Check current: Fed funds rate, 10y yield, 2y/10y spread, CPI YoY, core CPI, HY OAS, SPY 200-day spread, 252-day drawdown, 60-day momentum, `beta_90d` for all symbols. Treat all as unverified until live-checked. | **Ongoing** (deployment gate) |

**Suggested fix order (plain English):**  
1. **Fix risk/reward** (stop vs target).  
2. **Reconcile target definition** (band vs point).  
3. **Clean symbol universe by beta** (filter or raise cap).  
4. **Add `spy_mom_60` and other missing macro features**.  
5. **Clarify hold/exit rule** (combine 48h auto / 7d human).  
6. **Compute regime from t-1 only; drop or keep `market_regime_id` consistently**.  
7. **Verify/update regime thresholds against live SPY**.  
8. **Re-calibrate all entry/challenger thresholds** on updated features/universe.  
9. **Run challenger pipeline**; if metrics pass champion gates (win rate ≥52%, expectancy ≥+0.15%/trade, drawdown ≤8%), then consider human approval for deployment.

---

### 5. Summary for the Team (Plain English)
- **The math is broken right now:** You’re risking exactly what you can gain (1.5% vs 1.5%). Fix the stop or widen the target before you do anything else.
- **The model’s target and the strategy’s exit band don’t match:** Decide whether the model predicts “will it move 1–1.5%?” or “will it move exactly 1.25%?” and make the rules match.
- **Your symbol list may not be low-beta:** MSFT and AAPL probably exceed a true 0.85 beta cap. Check each name’s 90-day beta and trim or adjust the cap.
- **You’re missing key macro features:** The model has no 60-day SPY momentum (which the regime thresholds explicitly use), and no real yields, inflation, credit spreads, or VIX. Add at minimum `spy_mom_60` first, then the macro suite if you want regime-aware predictions.
- **Regime features may be leaking:** If `market_regime_id` is computed from the same period as the target, the model is peeking forward. Compute it from yesterday’s data only, or drop it from the feature set if you’re gating entries strictly by regime.
- **The model has almost no edge (AUC≈0.574):** The current entry/exit thresholds (0.56 prob, 52% win rate, +0.15% expectancy) are almost certainly uncalibrated. Re‑estimate them after you fix the above.
- **Hold windows are ambiguous:** Write one clear rule combining the 48-hour auto-close and the 7-day human-review requirement, then back-test it.
- **Live data check is mandatory before deployment:** Fed funds, Treasury yields, SPY spreads, CPI, HY credit spreads, and current beta values all need to be verified against a live terminal. None of that exists in the repo snapshot.

**Next concrete step:**  
I can generate a config diff that updates `stop_loss_pct`, reconciles the target definition, and adds `spy_mom_60` to the feature list—ready for a PR. Just confirm which risk/reward convention you want to test first (tighter stop with current target, or wider target with current stop), and I’ll output the exact old‑to‑new values.

## 5. Model & Champion/Challenger Report
## Available metrics (repo context only)

| Metric | Value | Source |
|---|---|---|
| `val_roc_auc` | ≈ 0.574 | `models/candidate/train_metrics.json` |
| `val_log_loss` | ≈ 0.552 | `models/candidate/train_metrics.json` |
| `train_samples` | 24,316 | `models/candidate/train_metrics.json` |
| `val_samples` | 5,225 | `models/candidate/train_metrics.json` |
| `min_challenger_win_rate` (gate) | 0.52 | `config/strategy_config.py` |
| `min_challenger_expectancy` (gate) | +0.15% net per trade | `config/strategy_config.py` |
| `max_allowed_drawdown` (gate) | 0.08 | `config/strategy_config.py` |

**Not found in repo context:** win rate, per-trade expectancy, drawdown figures, actual `beta_90d` for each symbol, current live SPY regime, live macro values (Fed funds, CPI, HY spread, etc.).

---

## Blocking defects (from the updated economic principles)

1. **Broken risk/reward symmetry (High).** `target_profit_max = 1.5%` and `stop_loss_pct = 1.5%`. Best possible outcome = max loss. No positive expectancy is possible unless win rate > 50%; for +0.15% net with symmetric 1.5%/−1.5% bounds, win rate must exceed 55% — which conflicts with the gate `min_challenger_win_rate = 0.52`.
2. **Target definition mismatch (Medium).** Model target is a point at 1.25% (`TARGET_RETURN_THRESHOLD = 0.0125`); strategy entry rule requires hitting the band [1.0%, 1.5%] within 48h. The model cannot directly produce band-hit probabilities.
3. **Symbol universe vs beta cap (Medium).** `DEFAULT_SYMBOLS` includes MSFT, AAPL (typically > 0.85 beta), but `max_beta = 0.85`. No `beta_90d` values exist in repo context to verify.
4. **Regime leakage risk (High).** `market_regime_id` is in `FEATURE_COLUMNS`, while `allowed_entry_regimes = [1, 2]` (bear excluded). If the regime is computed from the same period as the target, the model can peek forward.
5. **Hold/exit rule ambiguity (Medium).** `max_auto_hold_hours = 48` vs `human_review_hold_days = 7` — no explicit rule for auto-close vs human approval.
6. **Weak model (High).** Val ROC AUC ≈ 0.574 is barely above random (0.5); `min_entry_probability = 0.56` is likely uncalibrated and unattainable.
7. **Missing features (Medium/High).** `spy_mom_60` is referenced by regime thresholds (`BULL_MOM_60 = 0.03`) but absent from `FEATURE_COLUMNS`; real yield, Fed funds, CPI YoY, HY spread, VIX, and market breadth are also absent.

---

## Candidate plan evaluation (updated principles + clean features assumed)

| # | Plan | Verdict |
|---|---|---|
| 1 | Fix risk/reward: tighten stop (0.5–0.75%) or widen target (e.g., 2–4%) | **Blocking.** Must be done first; with current symmetric 1.5%/1.5%, no gate can pass. |
| 2 | Reconcile target: band [1.0%, 1.5%] vs point 1.25% | **Blocking.** Model and entry rule must use the same convention before retraining. |
| 3 | Clean symbol universe by `beta_90d <= 0.85` | **Blocking/unknown.** MSFT/AAPL likely violate the cap; no beta data in repo context to confirm. |
| 4 | Decide bear-regime policy; compute regime from t−1 only; drop `market_regime_id` if gating is strict | **High risk.** Leakage must be removed; bear policy must be explicit. |
| 5 | Add missing features: `spy_mom_60`, real yield, Fed funds, CPI YoY, HY spread, VIX, market breadth | **Required.** `spy_mom_60` is the minimum; others are needed for regime-aware features. |
| 6 | Clarify hold/exit: auto-close if no target within 48h; at 7 days any sale needs human approval | **Required.** Ambiguity blocks back-testing. |
| 7 | Recalibrate thresholds (`min_entry_probability`, `min_challenger_win_rate`, `min_challenger_expectancy`, `max_allowed_drawdown`) on out-of-sample data | **Required.** Current values (0.56, 0.52, +0.15%, 8%) are uncalibrated given AUC ≈ 0.574. |

---

## Gate check

- **Win rate ≥ 0.52:** Not found in repo context. Cannot verify.
- **Expectancy ≥ +0.15% per trade:** Not found in repo context. Cannot verify. Moreover, with the current symmetric 1.5% target max / 1.5% stop, +0.15% net expectancy would require a win rate above ~55%, contradicting the 0.52 gate.
- **Drawdown ≤ 8%:** Not found in repo context. Cannot verify.

Even if win rate/expectancy/drawdown were available, the candidate fails on the broken risk/reward symmetry and the weak model (AUC ≈ 0.574), so the promotion gates could not be reasonably expected to pass.

---

## Recommendation: HOLD

Plain English: The candidate model plan cannot be promoted. The math is broken (target max = stop loss = 1.5%), the model has almost no edge (val ROC AUC ≈ 0.574, near random), the target definition and symbol universe are inconsistent, regime leakage is a risk, and no win rate, expectancy, or drawdown figures exist in the repo context to check against the promotion gates (win rate ≥ 0.52, expectancy ≥ +0.15%/trade, drawdown ≤ 8%). Fix the risk/reward asymmetry, reconcile the target convention, clean the symbol universe, remove regime leakage, add the missing features (at least `spy_mom_60`), clarify the hold/exit rule, and recalibrate all thresholds on out-of-sample data. Only then can a meaningful promote/hold decision be made.

## 6. Risk & Execution Guardrail Review
# Live Risk Rules Review — Investment_Model_ML (2026-12-03)

**Classification:** Risk Management & Trade Execution Specialist Review  
**Authority:** Capital preservation and human approval gates are non-negotiable.  
**Context:** Repository snapshot only — **no live market data available**. All macro/regime figures require live verification before any trade execution.

---

## 1. Current Risk Parameters (Repo Facts)

| Parameter | Value | Source |
|---|---|---|
| `target_profit_min` | 1.0% | `config/strategy_config.py` |
| `target_profit_max` | 1.5% | `config/strategy_config.py` |
| `stop_loss_pct` | 1.5% | `config/strategy_config.py` |
| `max_auto_hold_hours` | 48h | `config/strategy_config.py` |
| `human_review_hold_days` | 7 days | `config/strategy_config.py` |
| `max_beta` | 0.85 | `config/strategy_config.py` |
| `max_positions` | 8 | `config/strategy_config.py` |
| `max_position_weight` | 12% | `config/strategy_config.py` |
| `min_entry_probability` | 0.56 | `config/strategy_config.py` |
| `allowed_entry_regimes` | [1, 2] (neutral, bull) | `config/strategy_config.py` |
| `min_challenger_win_rate` | 0.52 | `config/strategy_config.py` |
| `min_challenger_expectancy` | +0.15%/trade | `config/strategy_config.py` |
| `max_allowed_drawdown` | 8% | `config/strategy_config.py` |
| Model target (`TARGET_RETURN_THRESHOLD`) | 1.25% over 2 days | `src/ml_pipeline/config.py` |
| Model val ROC AUC | ≈ 0.574 | `models/candidate/train_metrics.json` |

---

## 2. Safety-Critical Defects (Blocking — Must Fix Before Any Live Trading)

### 2.1 Broken Risk/Reward Symmetry — **CRITICAL**
- **Rule:** `target_profit_max = 1.5%` and `stop_loss_pct = 1.5%` → **maximum reward = maximum risk**.
- **Consequence:** Positive expectancy requires win rate > 50%. For the gate `min_challenger_expectancy = +0.15%/trade` with symmetric ±1.5% bounds, win rate must exceed **~55%** — but the promotion gate only requires `min_challenger_win_rate = 0.52`.
- **Model reality:** Val ROC AUC ≈ 0.574 (barely above random 0.5). No evidence the model can achieve 55%+ win rate.
- **Required fix (choose one):**
  - **Option A:** Tighten stop to 0.5–0.75% (e.g., `stop_loss_pct = 0.005`–`0.0075`) keeping 1.0–1.5% target band.
  - **Option B:** Widen target band to 2.0–4.0% (e.g., `target_profit_min = 0.02`, `target_profit_max = 0.04`) keeping 1.5% stop.
  - **Then:** Re-derive `min_challenger_expectancy` from the new payoff structure.

### 2.2 Hold/Exit Rule Ambiguity — **CRITICAL**
- **Conflict:** `max_auto_hold_hours = 48` vs `human_review_hold_days = 7`. No explicit rule for:
  - What happens at 48h if target not hit? (Auto-close? Roll? Reduce?)
  - Can a position survive to 7 days? If so, **what triggers the human review** — any sale, or only a sale below cost?
- **Risk:** Undefined behavior → uncontrolled overnight/weekend exposure, missed stops, or unauthorized holds.
- **Required fix:** Write one unambiguous rule. Example:
  > "If target not hit within 48h, auto-close at next market open. If position remains open at 7 calendar days (exception only), **any** sale requires written human approval with documented rationale."

### 2.3 Regime Leakage in Features — **HIGH**
- `market_regime_id` ∈ `FEATURE_COLUMNS` while `allowed_entry_regimes = [1, 2]` gates entries.
- If regime is computed from same-period data as the target, the model **peeks forward**.
- **Required fix:** Compute regime strictly from **t−1** (prior close only). Drop `market_regime_id` from features if gating is strict; otherwise ensure no look-ahead.

### 2.4 Symbol Universe Violates Beta Cap — **HIGH**
- `DEFAULT_SYMBOLS` includes MSFT, AAPL (typically β > 0.85) but `max_beta = 0.85`.
- **No `beta_90d` values in repo context** — cannot verify compliance.
- **Required fix:** Compute `beta_90d` for every symbol. Filter to `beta ≤ 0.85` **or** raise `max_beta` with documented rationale.

### 2.5 Target Definition Mismatch — **HIGH**
- Model predicts point target: `TARGET_RETURN_THRESHOLD = 1.25%` over 2 days.
- Strategy entry rule requires probability of hitting **band [1.0%, 1.5%]** within 48h.
- Model cannot produce band-hit probabilities; `min_entry_probability = 0.56` is uncalibrated.
- **Required fix:** Pick one convention and retrain:
  - **Band approach:** Train model to predict P(1.0% ≤ return ≤ 1.5% in 48h).
  - **Point approach:** Recalibrate `min_entry_probability` to empirical band-hit rate at 1.25% threshold.

### 2.6 Weak Model Edge — **HIGH**
- Val ROC AUC ≈ 0.574 ≈ random. `min_entry_probability = 0.56` likely unattainable.
- Champion/challenger gates (win rate ≥ 0.52, expectancy ≥ +0.15%) **uncalibrated** to this model.
- **Required fix:** Recalibrate all thresholds on **out-of-sample** data after fixing 2.1–2.5.

---

## 3. Missing Features Required for Regime-Aware Risk (Must Add Before Live)

| Missing Feature | Why Required | Repo Reference |
|---|---|---|
| `spy_mom_60` (60-day SPY momentum) | Regime threshold `BULL_MOM_60 = 0.03` exists but feature absent | `src/ml_pipeline/config.py` |
| Real yield (10y TIPS or nominal) | Discount rate driver for low-beta equities | Economic principles |
| Fed funds rate | Policy anchor for rate-sensitive names (utilities, staples) | Economic principles |
| CPI YoY / Core CPI | Inflation persistence → rate path → valuation compression | Economic principles |
| HY OAS / BBB spread | Credit stress → equity risk premium, defensive rotation | Economic principles |
| VIX / VIX term structure | Fear gauge, regime confirmation, option-implied vol | Economic principles |
| Market breadth (adv/decl, new highs/lows) | Participation health, divergence signals | Economic principles |

**Minimum viable add:** `spy_mom_60` (matches existing regime constant). Others strongly recommended for regime-aware position sizing.

---

## 4. Human Approval Gates — Non-Negotiable Requirements

| Gate | Current State | Required Action |
|---|---|---|
| **Pre-trade entry** | `min_entry_probability = 0.56` (uncalibrated) | **Block:** No live entry until model recalibrated and probability threshold validated on OOS data. |
| **Position sizing** | `max_position_weight = 12%`, `max_positions = 8` | **Verify:** Confirm beta-filtered universe respects 12%/name and 8-name cap. |
| **Stop-loss execution** | `stop_loss_pct = 1.5%` (symmetric with target) | **Block:** Must fix risk/reward (Section 2.1) before any stop can be meaningful. |
| **48-hour auto-exit** | `max_auto_hold_hours = 48` (ambiguous) | **Block:** Must codify explicit auto-close rule (Section 2.2). |
| **7-day human sell approval** | `human_review_hold_days = 7` (ambiguous trigger) | **Block:** Must define exact trigger and approval workflow (Section 2.2). |
| **Regime gate** | `allowed_entry_regimes = [1, 2]` (bear excluded) | **Verify live:** Check current SPY regime against `BULL_SPREAD_200`, `BEAR_SPREAD_200`, `BEAR_DRAWDOWN_252`, `BULL_MOM_60` **today**. If bear → **strategy flat, no entries**. |
| **Champion promotion** | Win rate ≥ 0.52, expectancy ≥ +0.15%, DD ≤ 8% | **Block:** No promotion until OOS validation with fixed risk/reward and recalibrated thresholds. |

---

## 5. Live Verification Checklist (Execute Before Any Trade)

> **All items below require live data as of 2026-12-03. Do not proceed without confirmation.**

| Check | Source | Threshold / Action |
|---|---|---|
| SPY 200-day spread | Live SPY data | > +2% → bull; < −2% → bear |
| SPY 252-day drawdown | Live SPY data | < −10% → bear |
| SPY 60-day momentum | Live SPY data | > +3% → bull |
| Current regime ID | Derived from above | If 0 (bear) → **no entries allowed** |
| `beta_90d` for each `DEFAULT_SYMBOLS` | Live price data | All ≤ 0.85? If not → filter or raise cap |
| Fed funds rate | FRED / Bloomberg | Document level |
| 10y Treasury yield | Live | Document level |
| 2y/10y spread | Live | Document level |
| CPI YoY / Core CPI | BLS | Document level |
| HY OAS | Bloomberg / FRED | Document level |
| VIX spot & term | Live | Document level |
| Market breadth (adv/decl) | Live | Document level |

---

## 6. Required Config Diff (Minimum to Unblock)

```python
# config/strategy_config.py — PROPOSED CHANGES (choose ONE risk/reward option)

# OPTION A: Tighter stop (preferred for fast-turnover)
stop_loss_pct: float = 0.0075        # 0.75% stop (was 1.5%)
target_profit_min: float = 0.010     # 1.0% min target (unchanged)
target_profit_max: float = 0.015     # 1.5% max target (unchanged)

# OPTION B: Wider target (if strategy mandates 1.5% stop)
# stop_loss_pct: float = 0.015
# target_profit_min: float = 0.020   # 2.0% min target
# target_profit_max: float = 0.040   # 4.0% max target

# UNIFIED HOLD/EXIT RULE (replace both max_auto_hold_hours + human_review_hold_days)
max_auto_hold_hours: int = 48
human_review_trigger_days: int = 7
# RULE: "Auto-close at next open if target not hit within 48h.
#        If position held ≥ 7 calendar days, ANY sale requires
#        written human approval with documented rationale."

# REGIME LEAKAGE FIX
# Drop 'market_regime_id' from FEATURE_COLUMNS in src/ml_pipeline/config.py
# Compute regime at t-1 only for gating.

# SYMBOL UNIVERSE
# Add runtime beta filter: beta_90d <= max_beta (0.85) before entry.

# THRESHOLDS — MARK AS UNCALIBRATED UNTIL OOS VALIDATION
min_entry_probability: float = 0.56        # TODO: recalibrate
min_challenger_win_rate: float = 0.52      # TODO: recalibrate
min_challenger_expectancy: float = 0.0015  # TODO: recalibrate after risk/reward fix
max_allowed_drawdown: float = 0.08         # TODO: validate
```

---

## 7. Decision: **HOLD — NO LIVE TRADING UNTIL ALL BLOCKING ITEMS RESOLVED**

| Blocking Item | Status | Owner | Deadline |
|---|---|---|---|
| Fix risk/reward symmetry (2.1) | ❌ Open | Quant/Strategy | Before next backtest |
| Codify unambiguous hold/exit rule (2.2) | ❌ Open | Risk/Execution | Before next backtest |
| Remove regime leakage (2.3) | ❌ Open | ML Engineering | Before retrain |
| Beta-filter symbol universe (2.4) | ❌ Open | Data/Quant | Before next backtest |
| Reconcile target definition (2.5) | ❌ Open | ML/Strategy | Before retrain |
| Recalibrate all thresholds on OOS (2.6) | ❌ Open | Quant | After above fixes |
| Add `spy_mom_60` + macro features (Section 3) | ❌ Open | Data/ML | Before retrain |
| Live regime & macro verification (Section 5) | ❌ Open | Risk | Daily pre-market |

**No capital at risk until every ❌ above becomes ✅ with documented evidence.**
