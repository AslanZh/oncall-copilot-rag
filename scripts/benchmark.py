"""Benchmark the RAG subsystem on the hard evaluation set (see reports/advanced_rag_report.md).

Retrieval metrics (chunk level: a hit needs the right document AND section):
  - Context Recall@k for k in --ks (primary target metric: Recall@3, see report section 2.3)
  - MRR@5 of the first relevant chunk, document-level Hit@5, retrieval latency
Answer metrics (--with-llm): key-fact recall on in-scope questions, refusal rate on out-of-scope ones.

Results are broken down by split (dev / test / all) and by query category. Retrieval over a fixed
index is deterministic; LLM steps (follow-up rewriting, answers) are repeated --repeats times.
Pass --compare to run a paired bootstrap of --metric (default Recall@3) against an earlier run.

Usage:
    python scripts/benchmark.py --label baseline
    python scripts/benchmark.py --label baseline --with-llm
    python scripts/benchmark.py --label hybrid --compare reports/results/baseline.json
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rich.console import Console  # noqa: E402
from rich.progress import track  # noqa: E402

from oncall_rag.rag import RagPipeline  # noqa: E402

console = Console()
REFUSAL_MARKERS = ("doesn't cover", "does not cover", "not covered", "no information", "does not contain",
                   "doesn't contain", "not mentioned", "not in the knowledge base", "cannot find", "can't find",
                   "don't have information", "do not have information", "not provided", "no relevant")
SPLITS = ("test", "dev", "all")


def mean(values) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def percentile(values, q: float) -> float | None:
    values = sorted(values)
    if not values:
        return None
    return values[min(len(values) - 1, round(q * (len(values) - 1)))]


def retrieval_scores(hits, expected: list[dict], ks: list[int]) -> dict:
    keys = [(h.doc_id, h.heading) for h in hits]
    want = {(e["doc_id"], e["section"]) for e in expected}
    scores = {f"recall@{k}": len(want & set(keys[:k])) / len(want) for k in ks}
    first = next((r for r, key in enumerate(keys[:5], 1) if key in want), None)
    scores["mrr@5"] = 1 / first if first else 0.0
    scores["doc_hit@5"] = float(any(h.doc_id in {e["doc_id"] for e in expected} for h in hits[:5]))
    return scores


def run(args) -> dict:
    items = [json.loads(line) for line in Path(args.questions).read_text(encoding="utf-8").splitlines() if line.strip()]
    rag = RagPipeline()
    settings = rag.settings
    ks = sorted(int(k) for k in args.ks.split(","))
    max_k = max(ks + [settings.top_k])
    rag.retrieve("warm-up query")  # load the embedding (and re-ranking) model before timing anything
    reused = {}
    if args.reuse_queries:
        prior = json.loads(Path(args.reuse_queries).read_text(encoding="utf-8"))
        reused = {r["id"]: r["queries"] for r in prior["results"]}

    results = []
    for item in track(items, description=f"[{args.label}] evaluating", console=console):
        history = item.get("history", [])
        in_scope = bool(item["expected_chunks"])
        # Follow-ups go through the LLM rewriting step, which is not deterministic: repeat it, or reuse the
        # rewrites of an earlier run so that two retrieval strategies are compared on identical queries.
        fixed = reused.get(item["id"]) if history else None
        runs = len(fixed) if fixed else args.repeats if history else 1
        per_run, queries, latencies, answers, llm_errors = [], [], [], [], 0
        for run_idx in range(runs):
            if fixed:
                query = fixed[run_idx]
            else:
                query = rag.condense_query(item["question"], history) if history else item["question"]
            t0 = time.perf_counter()
            hits = rag.retrieve(query, k=max_k)
            latency = (time.perf_counter() - t0) * 1000
            queries.append(query)
            if not history:
                latencies.append(latency)
            if in_scope:
                per_run.append(retrieval_scores(hits, item["expected_chunks"], ks))
            if args.with_llm:
                context = hits[:settings.top_k]
                for _ in range(args.repeats if not history else 1):
                    try:
                        answers.append(rag.llm.complete(rag.build_messages(item["question"], context, history)))
                    except Exception as exc:  # a slow local LLM must not kill a long run
                        console.print(f"[yellow]{item['id']}: LLM call failed ({type(exc).__name__}), skipped[/]")
                        llm_errors += 1

        row = {"id": item["id"], "category": item["category"], "split": item["split"],
               "question": item["question"], "queries": queries, "latency_ms": latencies,
               "top_chunks": [f"{h.doc_id} / {h.heading}" for h in hits[:5]]}
        if in_scope:
            row.update({m: mean(r[m] for r in per_run) for m in per_run[0]})
        if args.with_llm:
            facts = item["must_include"]
            if in_scope:
                row["fact_recall"] = mean(sum(f.lower() in a.lower() for f in facts) / len(facts) for a in answers)
            else:
                row["refusal_rate"] = mean(float(any(m in a.lower() for m in REFUSAL_MARKERS)) for a in answers)
            row["answers"], row["llm_errors"] = answers, llm_errors
        results.append(row)

    metric_names = [f"recall@{k}" for k in ks] + ["mrr@5", "doc_hit@5"]
    if args.with_llm:
        metric_names += ["fact_recall", "refusal_rate"]

    def summarize(rows) -> dict:
        out = {"n_in_scope": sum(1 for r in rows if "mrr@5" in r)}
        out.update({m: mean(r.get(m) for r in rows) for m in metric_names})
        lat = [x for r in rows for x in r["latency_ms"]]
        out["latency_p50_ms"], out["latency_p95_ms"] = percentile(lat, 0.5), percentile(lat, 0.95)
        return out

    by_split = {s: summarize([r for r in results if s == "all" or r["split"] == s]) for s in SPLITS}
    categories = list(dict.fromkeys(r["category"] for r in results))
    by_category = {c: summarize([r for r in results if r["category"] == c]) for c in categories}
    config = {
        "retrieval_strategy": getattr(settings, "retrieval_strategy", "dense"),
        "embedding_model": settings.embedding_model, "top_k": settings.top_k, "min_score": settings.min_score,
        "chunk_max_chars": settings.chunk_max_chars, "chunk_overlap_chars": settings.chunk_overlap_chars,
        "llm_model": settings.llm_model, "repeats": args.repeats, "with_llm": args.with_llm,
        "reuse_queries": Path(args.reuse_queries).name if args.reuse_queries else None,
    }
    for name in ("rerank_model", "rerank_candidates", "rerank_annotations", "rerank_fusion", "enrich_chunks",
                 "hybrid_candidates", "rrf_k"):
        if hasattr(settings, name):
            config[name] = getattr(settings, name)
    return {"label": args.label, "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "questions": str(Path(args.questions).relative_to(ROOT)), "config": config,
            "by_split": by_split, "by_category": by_category, "results": results}


def paired_bootstrap(base: dict, new: dict, metric: str, split: str, n: int = 10_000, seed: int = 7) -> dict:
    """Paired bootstrap over questions of the difference new - base."""
    b = {r["id"]: r[metric] for r in base["results"] if metric in r and (split == "all" or r["split"] == split)}
    a = {r["id"]: r[metric] for r in new["results"] if metric in r and (split == "all" or r["split"] == split)}
    ids = sorted(set(a) & set(b))
    diffs = [a[i] - b[i] for i in ids]
    rng = random.Random(seed)
    boots = sorted(statistics.fmean(rng.choices(diffs, k=len(diffs))) for _ in range(n))
    base_mean, new_mean = statistics.fmean(b[i] for i in ids), statistics.fmean(a[i] for i in ids)
    return {"metric": metric, "split": split, "n": len(ids), "base": base_mean, "new": new_mean,
            "abs_diff": new_mean - base_mean,
            "rel_diff": (new_mean - base_mean) / base_mean if base_mean else None,
            "ci95": [boots[int(0.025 * n)], boots[int(0.975 * n) - 1]],
            "improved": sum(d > 0 for d in diffs), "worse": sum(d < 0 for d in diffs)}


def fmt(v) -> str:
    return "-" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v)


def to_markdown(res: dict, comparison: dict | None) -> str:
    metric_cols = [m for m in next(iter(res["by_split"].values())) if m not in ("latency_p50_ms", "latency_p95_ms")]
    metric_cols = [m for m in metric_cols if any(s.get(m) is not None for s in res["by_split"].values())]
    lines = [f"### Run `{res['label']}` ({res['timestamp']})", "",
             "Config: " + ", ".join(f"`{k}={v}`" for k, v in res["config"].items()), "",
             "**By split**", "",
             "| split | " + " | ".join(metric_cols) + " | latency p50 / p95 ms |",
             "|---|" + "---|" * (len(metric_cols) + 1)]
    for split, s in res["by_split"].items():
        lines.append(f"| {split} | " + " | ".join(fmt(s[m]) for m in metric_cols)
                     + f" | {fmt(s['latency_p50_ms'])} / {fmt(s['latency_p95_ms'])} |")
    lines += ["", "**By category (dev + test)**", "",
              "| category | " + " | ".join(metric_cols) + " |", "|---|" + "---|" * len(metric_cols)]
    for cat, s in res["by_category"].items():
        lines.append(f"| {cat} | " + " | ".join(fmt(s[m]) for m in metric_cols) + " |")
    misses = [r for r in res["results"] if r.get("recall@3") is not None and r["recall@3"] < 1]
    lines += ["", f"**Questions with Recall@3 < 1** ({len(misses)})", "",
              "| id | split | recall@3 | recall@5 | question | top-5 retrieved |", "|---|---|---|---|---|---|"]
    for r in misses:
        q = r["question"].replace("|", "\\|")
        if r["queries"] and r["queries"][0] != r["question"]:
            q += f" → *{r['queries'][0]}*".replace("|", "\\|")
        lines.append(f"| {r['id']} | {r['split']} | {fmt(r['recall@3'])} | {fmt(r['recall@5'])} | {q} | {'; '.join(r['top_chunks'])} |")
    if comparison:
        c = comparison
        rel = "-" if c["rel_diff"] is None else f"{c['rel_diff'] * 100:+.1f}%"
        lines += ["", f"**Paired bootstrap vs `{c['baseline_label']}`** ({c['metric']}, {c['split']} split, "
                      f"n={c['n']}, 10,000 resamples)", "",
                  "| baseline | new | abs. diff | rel. diff | 95% CI of diff | questions better / worse |",
                  "|---|---|---|---|---|---|",
                  f"| {fmt(c['base'])} | {fmt(c['new'])} | {c['abs_diff']:+.3f} | {rel} | "
                  f"[{c['ci95'][0]:+.3f}, {c['ci95'][1]:+.3f}] | {c['improved']} / {c['worse']} |"]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--label", required=True, help="name of this run, e.g. baseline, hybrid, rerank")
    parser.add_argument("--questions", default=str(ROOT / "data" / "eval" / "hard_questions.jsonl"))
    parser.add_argument("--ks", default="3,5,10", help="comma-separated k values for Recall@k")
    parser.add_argument("--repeats", type=int, default=3, help="repetitions of non-deterministic LLM steps")
    parser.add_argument("--with-llm", action="store_true", help="also generate answers (slow)")
    parser.add_argument("--compare", help="earlier results JSON for a paired bootstrap of --metric")
    parser.add_argument("--metric", default="recall@3", help="metric for the bootstrap (primary target: recall@3)")
    parser.add_argument("--reuse-queries", help="results JSON whose follow-up rewrites are reused (removes LLM noise "
                                                "when comparing retrieval strategies)")
    parser.add_argument("--out-dir", default=str(ROOT / "reports" / "results"))
    args = parser.parse_args()

    res = run(args)
    comparison = None
    if args.compare:
        base = json.loads(Path(args.compare).read_text(encoding="utf-8"))
        comparison = paired_bootstrap(base, res, args.metric, "test")
        comparison["baseline_label"] = base["label"]
        res["comparison"] = comparison

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{args.label}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    md = to_markdown(res, comparison)
    (out_dir / f"{args.label}.md").write_text(md, encoding="utf-8")
    console.print(md)
    console.print(f"Saved {out_dir / (args.label + '.json')} and .md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
