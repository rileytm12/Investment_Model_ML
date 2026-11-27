from pathlib import Path
import json
import shutil
from config.strategy_config import STRATEGY_CFG
from src.training.evaluate import evaluate_model


def promote_if_better(
    champion_dir: str = "models/champion",
    candidate_dir: str = "models/candidate",
    processed_dir: str = "data/processed",
) -> dict:
    champ_path = Path(champion_dir)
    cand_path = Path(candidate_dir)
    champ_path.mkdir(parents=True, exist_ok=True)

    cand_model_file = cand_path / "model.joblib"
    if not cand_model_file.exists():
        raise FileNotFoundError(f"Candidate model not found at {cand_model_file}")

    cand_eval = evaluate_model(str(cand_model_file), processed_dir=processed_dir, split_prefix="test")
    champ_model_file = champ_path / "model.joblib"

    passes_hard_gates = (
        cand_eval["total_signals"] >= 10
        and cand_eval["win_rate"] >= STRATEGY_CFG.min_challenger_win_rate
        and cand_eval["expectancy"] >= STRATEGY_CFG.min_challenger_expectancy
        and cand_eval["max_drawdown"] <= STRATEGY_CFG.max_allowed_drawdown
    )

    promoted = False
    if not champ_model_file.exists():
        if passes_hard_gates:
            promoted = True
            reason = "Initial champion promoted after passing hard turnover & risk gates."
        else:
            reason = "Initial candidate did not meet baseline win-rate, expectancy, or drawdown gates."
    else:
        champ_eval = evaluate_model(str(champ_model_file), processed_dir=processed_dir, split_prefix="test")
        if passes_hard_gates and cand_eval["expectancy"] > champ_eval["expectancy"]:
            promoted = True
            reason = (
                f"Challenger expectancy ({cand_eval['expectancy']:.4%}) beat "
                f"Champion ({champ_eval['expectancy']:.4%})."
            )
        else:
            reason = "Challenger retained in candidate staging; Champion kept active."

    if promoted:
        for artifact in cand_path.glob("*"):
            shutil.copy2(artifact, champ_path / artifact.name)

    report = {"promoted": promoted, "reason": reason, "candidate_eval": cand_eval}
    (cand_path / "promotion_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(promote_if_better(), indent=2))
