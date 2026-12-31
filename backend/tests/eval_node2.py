"""
Evaluation script for LangGraph Node 2 (Query Understanding).

Usage (from backend/):
    .\venv\Scripts\python.exe tests\eval_node2.py
    .\venv\Scripts\python.exe tests\eval_node2.py --dataset nodes_2_testing.jsonl
    .\venv\Scripts\python.exe tests\eval_node2.py --limit 10 --prompt-version v1
    .\venv\Scripts\python.exe tests\eval_node2.py --use-fallback
"""

import argparse
import json
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

# Ensure backend/ is on sys.path when run directly
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.agent.nodes import query_understanding
from app.core.llm import get_groq_llm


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


def run_eval(dataset_path: Path, prompt_version: str, limit: int | None, use_fallback: bool) -> None:
    records = load_jsonl(dataset_path)
    if limit is not None:
        records = records[:limit]

    llm = None if use_fallback else get_groq_llm()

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
    print(f"\n=== Node 2 Evaluation ({dataset_path.name}, n={total}, prompt={prompt_version}, fallback={use_fallback}) ===")
    print(f"Execution Mode   : API={api_count}/{total}  |  Fallback={fallback_count}/{total}")
    print(f"Overall Accuracy : {accuracy:.3f}")

    print("\nPer-Category Metrics:")
    print(f"{'Category':<28} {'Prec':>6} {'Rec':>6} {'F1':>6} {'Support':>8}")
    print("-" * 58)
    for label in labels:
        stats = per_class[label]
        prec, rec, f1 = compute_prf(stats["tp"], stats["fp"], stats["fn"])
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

    print("\nLatency (ms):")
    print(
        f"mean={statistics.mean(latencies_ms):.1f}  "
        f"p50={percentile(latencies_ms, 0.50):.1f}  "
        f"p95={percentile(latencies_ms, 0.95):.1f}"
    )

    if missed_safety:
        print(f"\nMissed Safety / Emergency Queries ({len(missed_safety)}):")
        for m in missed_safety:
            print(
                f"  - [{m['id']}] pred={m['pred_type']} (emerg: {m['pred_emergency']}) | {m['query']}"
            )
    else:
        print("\nMissed Safety / Emergency Queries: 0")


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
        help="Run using deterministic fallback instead of Groq LLM.",
    )
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    if not dataset_path.is_absolute():
        dataset_path = BACKEND_DIR / dataset_path

    run_eval(dataset_path, args.prompt_version, args.limit, args.use_fallback)


if __name__ == "__main__":
    main()
