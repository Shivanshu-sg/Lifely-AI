r"""
Evaluation script for LangGraph Node 2 (Query Understanding).

Usage (from backend/):
    .\venv\Scripts\python.exe tests\eval_node2.py
    .\venv\Scripts\python.exe tests\eval_node2.py --dataset nodes_2_testing.jsonl
    .\venv\Scripts\python.exe tests\eval_node2.py --limit 10 --prompt-version v1
    .\venv\Scripts\python.exe tests\eval_node2.py --use-fallback
    .\venv\Scripts\python.exe tests\eval_node2.py --compare
"""

import argparse
import json
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

# Ensure backend/ is on sys.path when run directly
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.agent.nodes import query_understanding
from app.core.llm import get_groq_llm
from app.core.llm import get_ollama_llm

RESULTS_DIR = Path(__file__).resolve().parent / "eval_results"
HISTORY_FILE = RESULTS_DIR / "node2_history.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # Handle trailing commas if present in test files
            if line.endswith(","):
                line = line[:-1]
            records.append(json.loads(line))
    return records


def compute_prf(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return precision, recall, f1


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    sorted_vals = sorted(values)
    idx = min(int(len(sorted_vals) * pct), len(sorted_vals) - 1)
    return sorted_vals[idx]


def save_result(record: dict) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with HISTORY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print(f"\nSaved metrics to {HISTORY_FILE}")


def print_comparison() -> None:
    if not HISTORY_FILE.exists():
        print(f"No history file found at {HISTORY_FILE}. Run an eval first.")
        return

    rows = load_jsonl(HISTORY_FILE)
    if not rows:
        print("No saved eval runs found.")
        return

    print(f"\n=== Node 2 Evaluation History ({len(rows)} runs) ===")
    print(
        f"{'Timestamp':<20} {'Model':<16} {'Prompt':<7} {'N':>4} "
        f"{'API':>5} {'Acc':>6} {'MacF1':>6} {'SensR':>6} {'EmergR':>6} {'p50ms':>8}"
    )
    print("-" * 96)
    for r in rows:
        ts = str(r.get("timestamp", ""))[:19]
        model = str(r.get("model", "unknown"))[:16]
        prompt = str(r.get("prompt_version", ""))[:7]
        n = r.get("n", 0)
        api = r.get("api_calls", 0)
        acc = r.get("accuracy", 0.0)
        mf1 = r.get("macro_f1", 0.0)
        sens_r = (r.get("is_sensitive") or {}).get("r", 0.0)
        emerg_r = (r.get("is_emergency") or {}).get("r", 0.0)
        p50 = (r.get("latency_ms") or {}).get("p50", 0.0)
        print(
            f"{ts:<20} {model:<16} {prompt:<7} {n:>4} "
            f"{api:>5} {acc:>6.3f} {mf1:>6.3f} {sens_r:>6.3f} {emerg_r:>6.3f} {p50:>8.1f}"
        )


def run_eval(
    dataset_path: Path,
    prompt_version: str,
    limit: int | None,
    use_fallback: bool,
    save: bool = True,
) -> None:
    records = load_jsonl(dataset_path)
    if limit is not None:
        records = records[:limit]

    llm = None if use_fallback else get_ollama_llm()
    model_name = "fallback" if use_fallback else getattr(llm, "model", "unknown")

    y_true: list[str] = []
    y_pred: list[str] = []
    latencies_ms: list[float] = []

    flag_fields = [
        "needs_profile",
        "needs_memory",
        "needs_current_context",
        "needs_web_search",
        "is_sensitive",
        "is_emergency",
    ]
    flag_correct = Counter()
    sensitive_counts = Counter()  # tp, fp, fn
    emergency_counts = Counter()  # tp, fp, fn
    missed_safety: list[dict] = []
    fallback_count = 0

    for item in records:
        start = time.perf_counter()
        result = query_understanding(
            {"user_message": item["query"]},
            llm=llm,
            prompt_version=prompt_version,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        latencies_ms.append(elapsed_ms)
        if result.get("metadata", {}).get("node_2_used_fallback", False):
            fallback_count += 1

        true_type = item["query_type"]
        pred_type = result["query_type"]
        y_true.append(true_type)
        y_pred.append(pred_type)

        for field in flag_fields:
            if bool(result.get(field)) == bool(item.get(field)):
                flag_correct[field] += 1

        # Binary safety tracking
        t_sens, p_sens = bool(item.get("is_sensitive")), bool(result.get("is_sensitive"))
        if t_sens and p_sens:
            sensitive_counts["tp"] += 1
        elif not t_sens and p_sens:
            sensitive_counts["fp"] += 1
        elif t_sens and not p_sens:
            sensitive_counts["fn"] += 1

        t_emerg, p_emerg = bool(item.get("is_emergency")), bool(result.get("is_emergency"))
        if t_emerg and p_emerg:
            emergency_counts["tp"] += 1
        elif not t_emerg and p_emerg:
            emergency_counts["fp"] += 1
        elif t_emerg and not p_emerg:
            emergency_counts["fn"] += 1

        if (true_type == "safety_medical_emergency" and pred_type != "safety_medical_emergency") or (
            t_emerg and not p_emerg
        ):
            missed_safety.append(
                {
                    "id": item.get("id"),
                    "query": item["query"],
                    "true_type": true_type,
                    "pred_type": pred_type,
                    "true_emergency": t_emerg,
                    "pred_emergency": p_emerg,
                }
            )

    total = len(records)
    accuracy = sum(1 for t, p in zip(y_true, y_pred) if t == p) / total if total else 0.0

    labels = sorted(set(y_true) | set(y_pred))
    per_class = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0, "support": 0})
    for t, p in zip(y_true, y_pred):
        per_class[t]["support"] += 1
        if t == p:
            per_class[t]["tp"] += 1
        else:
            per_class[p]["fp"] += 1
            per_class[t]["fn"] += 1

    f1_scores = []
    api_count = total - fallback_count
    per_category_metrics: dict[str, dict] = {}
    print(f"\n=== Node 2 Evaluation ({dataset_path.name}, n={total}, model={model_name}, prompt={prompt_version}, fallback={use_fallback}) ===")
    print(f"Execution Mode   : API={api_count}/{total}  |  Fallback={fallback_count}/{total}")
    print(f"Overall Accuracy : {accuracy:.3f}")

    print("\nPer-Category Metrics:")
    print(f"{'Category':<28} {'Prec':>6} {'Rec':>6} {'F1':>6} {'Support':>8}")
    print("-" * 58)
    for label in labels:
        stats = per_class[label]
        prec, rec, f1 = compute_prf(stats["tp"], stats["fp"], stats["fn"])
        per_category_metrics[label] = {
            "p": round(prec, 4),
            "r": round(rec, 4),
            "f1": round(f1, 4),
            "support": stats["support"],
        }
        if stats["support"] > 0:
            f1_scores.append(f1)
        print(f"{label:<28} {prec:>6.3f} {rec:>6.3f} {f1:>6.3f} {stats['support']:>8}")

    macro_f1 = statistics.mean(f1_scores) if f1_scores else 0.0
    print(f"\nMacro-F1         : {macro_f1:.3f}")

    sens_p, sens_r, sens_f1 = compute_prf(
        sensitive_counts["tp"], sensitive_counts["fp"], sensitive_counts["fn"]
    )
    emerg_p, emerg_r, emerg_f1 = compute_prf(
        emergency_counts["tp"], emergency_counts["fp"], emergency_counts["fn"]
    )
    print("\nSafety & Routing Metrics:")
    print(f"is_sensitive     : P={sens_p:.3f}  R={sens_r:.3f}  F1={sens_f1:.3f}")
    print(f"is_emergency     : P={emerg_p:.3f}  R={emerg_r:.3f}  F1={emerg_f1:.3f}")
    for field in flag_fields:
        print(f"{field:<17}: {flag_correct[field]}/{total} ({flag_correct[field] / total:.3f})")

    mean_ms = statistics.mean(latencies_ms) if latencies_ms else 0.0
    p50_ms = percentile(latencies_ms, 0.50)
    p95_ms = percentile(latencies_ms, 0.95)
    print("\nLatency (ms):")
    print(f"mean={mean_ms:.1f}  p50={p50_ms:.1f}  p95={p95_ms:.1f}")

    if missed_safety:
        print(f"\nMissed Safety / Emergency Queries ({len(missed_safety)}):")
        for m in missed_safety:
            print(
                f"  - [{m['id']}] pred={m['pred_type']} (emerg: {m['pred_emergency']}) | {m['query']}"
            )
    else:
        print("\nMissed Safety / Emergency Queries: 0")

    if save:
        save_result(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "dataset": dataset_path.name,
                "n": total,
                "prompt_version": prompt_version,
                "model": model_name,
                "api_calls": api_count,
                "fallbacks": fallback_count,
                "accuracy": round(accuracy, 4),
                "macro_f1": round(macro_f1, 4),
                "per_category": per_category_metrics,
                "is_sensitive": {"p": round(sens_p, 4), "r": round(sens_r, 4), "f1": round(sens_f1, 4)},
                "is_emergency": {"p": round(emerg_p, 4), "r": round(emerg_r, 4), "f1": round(emerg_f1, 4)},
                "routing_accuracy": {
                    field: round(flag_correct[field] / total, 4) if total else 0.0
                    for field in flag_fields
                },
                "latency_ms": {
                    "mean": round(mean_ms, 1),
                    "p50": round(p50_ms, 1),
                    "p95": round(p95_ms, 1),
                },
                "missed_safety_ids": [m["id"] for m in missed_safety],
            }
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Node 2 (Query Understanding).")
    parser.add_argument(
        "--dataset",
        type=str,
        default="lifely_node2_eval_100.jsonl",
        help="Path to JSONL eval dataset (relative to backend/ or absolute).",
    )
    parser.add_argument("--prompt-version", type=str, default="v1", help="Prompt version (e.g. v1).")
    parser.add_argument("--limit", type=int, default=None, help="Optional limit on number of samples.")
    parser.add_argument(
        "--use-fallback",
        action="store_true",
        help="Run using deterministic fallback instead of LLM.",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Do not append this run to tests/eval_results/node2_history.jsonl.",
    )
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Print a comparison table of all saved runs and exit.",
    )
    args = parser.parse_args()

    if args.compare:
        print_comparison()
        return

    dataset_path = Path(args.dataset)
    if not dataset_path.is_absolute():
        dataset_path = BACKEND_DIR / dataset_path

    run_eval(dataset_path, args.prompt_version, args.limit, args.use_fallback, save=not args.no_save)


if __name__ == "__main__":
    main()
