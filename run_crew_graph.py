import json
import os
from datetime import date
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

load_dotenv()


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


def _run_role(role_label: str, system_prompt: str, task_prompt: str) -> str:
    openrouter_key = _get_clean_api_key()

    print(f"[{role_label}] Starting...")
    models = list(dict.fromkeys([m.strip() for m in FALLBACK_MODELS if m and m.strip()]))
    last_err: Exception | None = None

    for idx, model_name in enumerate(models):
        try:
            llm = _make_client(model_name, openrouter_key)
            response = llm.invoke(
                [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=task_prompt),
                ]
            )
            print(f"[{role_label}] Finished using {model_name}.")
            return _extract_text(response.content).strip()
        except Exception as exc:
            last_err = exc
            if idx < len(models) - 1:
                print(f"[{role_label}] {model_name} failed ({type(exc).__name__}), trying next model...")

    raise RuntimeError(f"[{role_label}] All models failed.") from last_err


def load_repo_context_node(state: InvestmentState) -> dict:
    print("[Repo Inspector] Reading repository config/validation/metric files...")
    ctx = collect_repo_context()
    print("[Repo Inspector] Done.")
    return {"repo_context": ctx}


def economics_researcher_node(state: InvestmentState) -> dict:
    system = (
        "You are the Economics & Market Regime Researcher. "
        "You track interest rates, inflation, yields, and equity breadth, and explain how shifting trends "
        "change old market assumptions in plain English. Clearly label any macro figures or claims that need "
        "live verification rather than stating unverified numbers as settled fact."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        f"Repository Context Snapshot:\n{state['repo_context']}\n\n"
        "Research current economic conditions and market trends as of the date above and update the "
        "economic principles for this project. Identify outdated assumptions, explain how current rates, "
        "inflation, and market trends affect low-beta large-cap stocks and SPY regimes, and specify "
        "parameter or feature updates to test next in plain English."
    )
    return {"economic_principles": _run_role("Economics Researcher", system, task)}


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
    return {"director_plan": _run_role("Managing Director", system, task)}


def data_specialist_node(state: InvestmentState) -> dict:
    system = (
        "You are the Data & Feature Engineering Specialist. "
        "You focus on clean OHLCV pipelines, rolling stats, regime inputs, and strict point-in-time integrity. "
        "Use ONLY the provided repository context for existing file values or validation metrics; if missing, "
        "explicitly state 'Not found in repo context' rather than guessing."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        f"Repository Context Snapshot:\n{state['repo_context']}\n\n"
        f"Updated Economic Principles:\n{state['economic_principles']}\n\n"
        f"Director Action Plan:\n{state['director_plan']}\n\n"
        "Review existing data/config context, align feature proposals with the updated economic principles "
        "without lookahead bias or missing-data distortion, and report any data gaps or fixes needed "
        "before training in plain English."
    )
    return {"data_report": _run_role("Data Specialist", system, task)}


def model_specialist_node(state: InvestmentState) -> dict:
    system = (
        "You are the Model Training & Champion/Challenger Specialist. "
        "You focus on out-of-sample win rate, net expectancy after fees, drawdown control, and preventing overfitting. "
        "Use ONLY metrics present in the repository context; if a metric is missing, say 'Not found in repo context'."
    )
    task = (
        f"Project: {state['project_name']} | Date: {state['current_date']}\n"
        f"Repository Context Snapshot:\n{state['repo_context']}\n\n"
        f"Updated Economic Principles:\n{state['economic_principles']}\n\n"
        f"Data Report:\n{state['data_report']}\n\n"
        "Evaluate candidate model plans using the updated economic principles and clean features, "
        "check any available win rate, expectancy, and drawdown figures against promotion gates, and "
        "recommend whether to promote or hold in plain English."
    )
    return {"model_report": _run_role("Model Specialist", system, task)}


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
    return {"risk_report": _run_role("Risk Specialist", system, task)}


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
    return {"portfolio_briefing": _run_role("Briefing Specialist", system, task)}


def write_brief_node(state: InvestmentState) -> dict:
    out_dir = Path("reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "investment_crew_brief.md"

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
    print("\nSaved full report to reports/investment_crew_brief.md")
