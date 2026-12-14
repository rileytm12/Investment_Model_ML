import json
import os
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from typing import TypedDict

import numpy as np
import pandas as pd

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

load_dotenv()


def _env_flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


ALLOW_REPO_WRITES = _env_flag("ALLOW_REPO_WRITES", False)
ALLOW_PIPELINE_RUNS = _env_flag("ALLOW_PIPELINE_RUNS", False)


class InvestmentState(TypedDict):
    project_name: str
    current_date: str
    repo_context: str
    economic_principles: str
    director_plan: str
    data_report: str
    model_report: str
    risk_report: str
    portfolio_briefing: str


FALLBACK_MODELS = [
    os.getenv("OPENROUTER_MODEL", "openrouter/free"),
    "openai/gpt-4o-mini",
    "anthropic/claude-3.5-haiku",
    "openrouter/free",
]


def _read_text_safe(path: Path, max_chars: int = 2500) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        return text[:max_chars] + ("\n... [truncated]" if len(text) > max_chars else "")
    except Exception as exc:
        return f"<error reading {path}: {exc}>"


def collect_repo_context(repo_root: Path | None = None) -> str:
    """Read-only inspection of config files, validation summaries, and model metrics."""
    root = repo_root or Path(__file__).resolve().parent
    candidate_patterns = [
        "*config*.py",
        "*strategy*.py",
        "*validate*.json",
        "*validation*.json",
        "*metrics*.json",
        "*champion*.json",
        "*challenger*.json",
        "*summary*.json",
        "*summary*.md",
    ]

    matches: list[Path] = []
    for pattern in candidate_patterns:
        try:
            for p in root.rglob(pattern):
                if any(part in {".venv", "venv", ".git", "__pycache__", "node_modules", "reports"} for part in p.parts):
                    continue
                if p.is_file() and p not in matches:
                    matches.append(p)
        except Exception:
            continue

    matches = sorted(matches, key=lambda x: len(str(x)))[:12]
    if not matches:
        return "No config, validation, or metric files matched in repository yet."

    sections: list[str] = []
    for p in matches:
        rel = p.relative_to(root)
        sections.append(f"### File: {rel}\n```\n{_read_text_safe(p)}\n```")

    return "\n\n".join(sections)[:8000]


def _make_client(model_name: str, api_key: str) -> ChatOpenAI:
    return ChatOpenAI(
        model=model_name,
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        temperature=0.2,
        timeout=45.0,
        max_retries=1,
    )


def _extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and item.get("text"):
                parts.append(item["text"])
            elif hasattr(item, "text") and item.text:
                parts.append(item.text)
            else:
                parts.append(str(item))
        return "\n".join(parts)
    return str(content)


def _get_clean_api_key() -> str:
    raw = os.getenv("OPENROUTER_API_KEY", "")
    cleaned = raw.strip()
    if not cleaned:
        raise RuntimeError(
            "OPENROUTER_API_KEY is missing or empty. Set it in .env locally or in GitHub Actions Secrets."
        )
    if not cleaned.isascii() or any(ch in cleaned for ch in ("\r", "\n", " ")):
        raise RuntimeError(
            "OPENROUTER_API_KEY contains invalid header characters (spaces, newlines, or non-ASCII)."
        )
    return cleaned


class EconomicsFindings(BaseModel):
    regime_summary: str = Field(description="Plain-English summary of current macro and market regime.")
    outdated_assumptions: list[str] = Field(description="Assumptions in the repo that appear outdated.")
    recommended_updates: list[str] = Field(description="Parameter or feature updates to test next.")
    verification_needed: list[str] = Field(description="Macro figures or claims requiring live verification.")


class DataFindings(BaseModel):
    pipeline_status: str = Field(description="Summary of existing data/config context and pipeline health.")
    feature_proposals: list[str] = Field(description="Feature proposals aligned with updated economic principles.")
    data_gaps: list[str] = Field(description="Missing data or repo context gaps ('Not found in repo context' if absent).")
    lookahead_checks: list[str] = Field(description="Point-in-time integrity and lookahead-bias checks.")


class ModelFindings(BaseModel):
    evaluation_summary: str = Field(description="Plain-English evaluation of candidate model plans.")
    metrics_observed: list[str] = Field(description="Win rate, expectancy, and drawdown figures from repo context.")
    promotion_decision: str = Field(description="Recommendation on whether to promote or hold.")
    next_experiments: list[str] = Field(description="Suggested challenger experiments.")


class RiskFindings(BaseModel):
    risk_status: str = Field(description="Overall risk and capital-preservation status.")
    guardrail_checks: list[str] = Field(description="Review of profit targets, stop-losses, 48h exits, and 7d sell-approval guard.")
    safety_flags: list[str] = Field(description="Identified safety risks or missing repo parameters.")
    required_approvals: list[str] = Field(description="Items requiring explicit human approval.")


class BriefingFindings(BaseModel):
    executive_summary: str = Field(description="Plain-English portfolio briefing summary.")
    key_takeaways: list[str] = Field(description="Key takeaways across economics, data, model, and risk.")
    risk_and_approvals: list[str] = Field(description="Current risk status and pending human approvals.")
    next_steps: list[str] = Field(description="Prioritized next steps.")


def get_llm(role: str):
    """Return a configured LLM client for the given role based on LLM_PROVIDER."""
    provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    if provider == "ollama":
        model_name = os.getenv("OLLAMA_MODEL", "hermes3:8b").strip() or "hermes3:8b"
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip() or "http://localhost:11434"
        return ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.2,
        )
    if provider == "openrouter":
        openrouter_key = _get_clean_api_key()
        model_name = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free"
        return _make_client(model_name, openrouter_key)
    raise ValueError(f"Unsupported LLM_PROVIDER={provider!r} for role={role!r}. Expected 'ollama' or 'openrouter'.")


def _format_structured_findings(findings: BaseModel) -> str:
    return json.dumps(findings.model_dump(), indent=2)


def _run_role(
    role: str,
    role_label: str,
    system_prompt: str,
    task_prompt: str,
    schema: type[BaseModel] | None = None,
) -> str:
    print(f"[{role_label}] Starting...")
    llm = get_llm(role)
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=task_prompt),
    ]
    if schema is not None:
        structured_llm = llm.with_structured_output(schema, method="json_schema")
        response = structured_llm.invoke(messages)
        print(f"[{role_label}] Finished (structured: {schema.__name__}).")
        return _format_structured_findings(response)

    response = llm.invoke(messages)
    print(f"[{role_label}] Finished.")
    return _extract_text(response.content).strip()


def load_repo_context_node(state: InvestmentState) -> dict:
    print("[Repo Inspector] Reading repository config/validation/metric files...")
    ctx = collect_repo_context()
    print("[Repo Inspector] Done.")
    return {"repo_context": ctx}


def _fetch_macro_snapshot(timeout_sec: float = 5.0) -> str:
    """Best-effort fetch of recent macro headlines/rates RSS; safe offline fallback."""
    url = "https://www.federalreserve.gov/feeds/press_all.xml"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Investment_Model_ML/1.0"})
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        items = root.findall(".//item")[:5]
        if not items:
            return "No recent macro headlines returned."
        lines = []
        for item in items:
            title = (item.findtext("title") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            if title:
                lines.append(f"- {title} ({pub_date})")
        return "\n".join(lines) if lines else "No recent macro headlines parsed."
    except Exception as exc:
        return f"Macro fetch unavailable ({type(exc).__name__}); relying on repository context."


def _collect_data_summary() -> str:
    """Inspect latest parquet/CSV artifact or invoke fetch_historical_data."""
    root = Path(__file__).resolve().parent
    ignored = {".venv", "venv", ".git", "__pycache__", "node_modules"}
    artifacts: list[Path] = []
    for pattern in ("*.parquet", "*.csv"):
        for p in root.rglob(pattern):
            if any(part in ignored for part in p.parts):
                continue
            if p.is_file():
                artifacts.append(p)

    df: pd.DataFrame | None = None
    source_desc = ""
    if artifacts:
        latest = max(artifacts, key=lambda p: p.stat().st_mtime)
        source_desc = f"artifact:{latest.relative_to(root)}"
        df = pd.read_parquet(latest) if latest.suffix == ".parquet" else pd.read_csv(latest)
    else:
        from src.ml_pipeline.fetcher import fetch_historical_data

        source_desc = "fetch_historical_data()"
        df = fetch_historical_data()

    if df is None or df.empty:
        return json.dumps({"source": source_desc, "rows": 0, "missing_values": 0, "latest_timestamp": None})

    ts_col = next((c for c in ("timestamp", "date", "datetime") if c in df.columns), None)
    latest_ts = str(pd.to_datetime(df[ts_col]).max()) if ts_col else None
    summary = {
        "source": source_desc,
        "rows": int(len(df)),
        "missing_values": int(df.isna().sum().sum()),
        "latest_timestamp": latest_ts,
    }
    return json.dumps(summary, indent=2)


def _run_champion_challenger_eval() -> str:
    """Run HistGradientBoostingClassifier evaluation when ALLOW_PIPELINE_RUNS=true."""
    if not _env_flag("ALLOW_PIPELINE_RUNS", False):
        return json.dumps({"status": "skipped", "reason": "ALLOW_PIPELINE_RUNS is false"})

    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
    from sklearn.model_selection import TimeSeriesSplit
    from src.ml_pipeline.config import PROCESSED_DATA_DIR

    npz_path = PROCESSED_DATA_DIR / "ml_splits.npz"
    if not npz_path.exists():
        return json.dumps({"status": "missing_splits", "path": str(npz_path)})

    data = np.load(npz_path)
    X_train, y_train = data["X_train"], data["y_train"]
    X_val, y_val = data["X_val"], data["y_val"]
    X_test, y_test = data["X_test"], data["y_test"]

    tscv = TimeSeriesSplit(n_splits=5)
    cv_aucs = []
    for tr_idx, va_idx in tscv.split(X_train):
        clf = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=150, random_state=42)
        clf.fit(X_train[tr_idx], y_train[tr_idx])
        probs = clf.predict_proba(X_train[va_idx])[:, 1]
        cv_aucs.append(float(roc_auc_score(y_train[va_idx], probs)))

    model = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=200, random_state=42)
    model.fit(X_train, y_train)
    val_probs = model.predict_proba(X_val)[:, 1]
    val_preds = (val_probs >= 0.5).astype(int)
    test_probs = model.predict_proba(X_test)[:, 1]
    test_preds = (test_probs >= 0.5).astype(int)

    report = {
        "status": "completed",
        "cv_5fold_roc_auc_mean": round(float(np.mean(cv_aucs)), 4),
        "val_roc_auc": round(float(roc_auc_score(y_val, val_probs)), 4),
        "val_precision": round(float(precision_score(y_val, val_preds, zero_division=0)), 4),
        "val_recall": round(float(recall_score(y_val, val_preds, zero_division=0)), 4),
        "val_acc": round(float(accuracy_score(y_val, val_preds)), 4),
        "test_roc_auc": round(float(roc_auc_score(y_test, test_probs)), 4),
        "test_precision": round(float(precision_score(y_test, test_preds, zero_division=0)), 4),
        "test_recall": round(float(recall_score(y_test, test_preds, zero_division=0)), 4),
    }
    return json.dumps(report, indent=2)


def economics_researcher_node(state: InvestmentState) -> dict:
    macro_snapshot = _fetch_macro_snapshot()
    system = (
        "You are the Economics & Market Regime Researcher. "
        "You track interest rates, inflation, yields, and equity breadth, and explain how shifting trends "
        "change old market assumptions in plain English. Clearly label any macro figures or claims that need "
        "live verification rather than stating unverified numbers as settled fact."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        f"Recent Macro Headlines/Rates Snapshot:\n{macro_snapshot}\n\n"
        f"Repository Context Snapshot:\n{state['repo_context']}\n\n"
        "Research current economic conditions and market trends as of the date above and update the "
        "economic principles for this project. Identify outdated assumptions, explain how current rates, "
        "inflation, and market trends affect low-beta large-cap stocks and SPY regimes, and specify "
        "parameter or feature updates to test next in plain English."
    )
    return {
        "economic_principles": _run_role(
            "economics_researcher",
            "Economics Researcher",
            system,
            task,
            schema=EconomicsFindings,
        )
    }


def managing_director_node(state: InvestmentState) -> dict:
    system = (
        "You are the Managing Director & Quantitative Portfolio Boss. "
        "You are a disciplined systematic trading lead who delegates tasks, verifies metrics against "
        "risk gates, and explains findings in plain English."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        "Review these updated economic principles alongside current economic conditions and trends:\n"
        f"{state['economic_principles']}\n\n"
        "Coordinate the specialists, enforce risk and lookahead rules, and deliver a clear, plain-English "
        "action plan separating what to test in challenger runs from what requires human approval."
    )
    return {"director_plan": _run_role("managing_director", "Managing Director", system, task)}


def data_specialist_node(state: InvestmentState) -> dict:
    data_summary = _collect_data_summary()
    system = (
        "You are the Data & Feature Engineering Specialist. "
        "You focus on clean OHLCV pipelines, rolling stats, regime inputs, and strict point-in-time integrity. "
        "Use ONLY the provided repository context and data summary for existing file values or validation metrics; "
        "if missing, explicitly state 'Not found in repo context' rather than guessing."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        f"Fetched/Artifact Data Summary:\n{data_summary}\n\n"
        f"Repository Context Snapshot:\n{state['repo_context']}\n\n"
        f"Updated Economic Principles:\n{state['economic_principles']}\n\n"
        f"Director Action Plan:\n{state['director_plan']}\n\n"
        "Review existing data/config context, summarize row counts, missing values, and latest bar timestamps, "
        "align feature proposals with the updated economic principles without lookahead bias or missing-data "
        "distortion, and report any data gaps or fixes needed before training in plain English."
    )
    return {
        "data_report": _run_role(
            "data_specialist",
            "Data Specialist",
            system,
            task,
            schema=DataFindings,
        )
    }


def model_specialist_node(state: InvestmentState) -> dict:
    eval_metrics = _run_champion_challenger_eval()
    system = (
        "You are the Model Training & Champion/Challenger Specialist. "
        "You focus on out-of-sample win rate, net expectancy after fees, drawdown control, and preventing overfitting. "
        "Use ONLY metrics present in the repository context or evaluation output; if a metric is missing, say 'Not found in repo context'."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        f"Champion-Challenger Evaluation Output:\n{eval_metrics}\n\n"
        f"Repository Context Snapshot:\n{state['repo_context']}\n\n"
        f"Updated Economic Principles:\n{state['economic_principles']}\n\n"
        f"Data Report:\n{state['data_report']}\n\n"
        "Evaluate candidate model plans using the updated economic principles and clean features, "
        "check any available ROC-AUC, precision, recall, win rate, expectancy, and drawdown figures against promotion gates, and "
        "recommend whether to promote or hold in plain English."
    )
    return {
        "model_report": _run_role(
            "model_specialist",
            "Model Specialist",
            system,
            task,
            schema=ModelFindings,
        )
    }


def risk_specialist_node(state: InvestmentState) -> dict:
    system = (
        "You are the Risk Management & Trade Execution Specialist. "
        "You treat capital preservation and human approval gates as non-negotiable across shifting market regimes. "
        "Ground existing parameters in the repository context; if absent, explicitly note 'Not found in repo context'."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        f"Repository Context Snapshot:\n{state['repo_context']}\n\n"
        f"Updated Economic Principles:\n{state['economic_principles']}\n\n"
        f"Model Evaluation:\n{state['model_report']}\n\n"
        "Review live risk rules, profit targets, stop-losses, 48-hour exits, and the 7-day human "
        "sell-approval guard against the updated economic principles, flagging safety risks and required approvals."
    )
    return {
        "risk_report": _run_role(
            "risk_specialist",
            "Risk Specialist",
            system,
            task,
            schema=RiskFindings,
        )
    }


def briefing_specialist_node(state: InvestmentState) -> dict:
    system = (
        "You are the Reporting & Portfolio Briefing Specialist. "
        "You distill technical metrics and economic shifts into clear, plain-English briefings and action items."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        f"Economic Principles:\n{state['economic_principles']}\n\n"
        f"Director Plan:\n{state['director_plan']}\n\n"
        f"Data Report:\n{state['data_report']}\n\n"
        f"Model Report:\n{state['model_report']}\n\n"
        f"Risk Report:\n{state['risk_report']}\n\n"
        "Compile these into a clear, plain-English portfolio briefing and action summary covering key "
        "takeaways, current risk status, pending human approvals, and next steps."
    )
    return {
        "portfolio_briefing": _run_role(
            "briefing_specialist",
            "Briefing Specialist",
            system,
            task,
            schema=BriefingFindings,
        )
    }


def write_brief_node(state: InvestmentState) -> dict:
    out_dir = Path("reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"daily_brief_{state['current_date']}.md"

    markdown = (
        f"# {state['project_name']} — Crew Briefing ({state['current_date']})\n\n"
        f"## 1. Portfolio Briefing\n{state['portfolio_briefing']}\n\n"
        f"## 2. Updated Economic Principles\n{state['economic_principles']}\n\n"
        f"## 3. Managing Director Action Plan\n{state['director_plan']}\n\n"
        f"## 4. Data & Feature Report\n{state['data_report']}\n\n"
        f"## 5. Model & Champion/Challenger Report\n{state['model_report']}\n\n"
        f"## 6. Risk & Execution Guardrail Review\n{state['risk_report']}\n"
    )
    out_path.write_text(markdown, encoding="utf-8")
    return {}


def build_graph():
    graph = StateGraph(InvestmentState)
    graph.add_node("repo_inspector", load_repo_context_node)
    graph.add_node("economics_researcher", economics_researcher_node)
    graph.add_node("managing_director", managing_director_node)
    graph.add_node("data_specialist", data_specialist_node)
    graph.add_node("model_specialist", model_specialist_node)
    graph.add_node("risk_specialist", risk_specialist_node)
    graph.add_node("briefing_specialist", briefing_specialist_node)
    graph.add_node("write_brief", write_brief_node)

    graph.add_edge(START, "repo_inspector")
    graph.add_edge("repo_inspector", "economics_researcher")
    graph.add_edge("economics_researcher", "managing_director")
    graph.add_edge("managing_director", "data_specialist")
    graph.add_edge("data_specialist", "model_specialist")
    graph.add_edge("model_specialist", "risk_specialist")
    graph.add_edge("risk_specialist", "briefing_specialist")
    graph.add_edge("briefing_specialist", "write_brief")
    graph.add_edge("write_brief", END)

    return graph.compile()


if __name__ == "__main__":
    app = build_graph()
    final_state = app.invoke(
        {
            "project_name": "Investment_Model_ML",
            "current_date": str(date.today()),
            "repo_context": "",
            "economic_principles": "",
            "director_plan": "",
            "data_report": "",
            "model_report": "",
            "risk_report": "",
            "portfolio_briefing": "",
        }
    )
    print(final_state["portfolio_briefing"])
    print(f"\nSaved full report to reports/daily_brief_{final_state['current_date']}.md")
