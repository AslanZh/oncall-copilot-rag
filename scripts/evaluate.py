"""Evaluate retrieval quality (and optionally answer quality) on a labelled question set.

Retrieval metrics (no LLM needed): Hit@1, Hit@3, Hit@5 and MRR over *documents*
(chunks are de-duplicated to their parent document, in rank order).
With --with-llm, each answer is also checked for the expected key facts and citations.

Usage:
    python scripts/evaluate.py
    python scripts/evaluate.py --with-llm --out data/eval/results.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rich.console import Console  # noqa: E402
from rich.table import Table  # noqa: E402

from oncall_rag.rag import RagPipeline  # noqa: E402

console = Console()


def ranked_doc_ids(hits) -> list[str]:
    seen: list[str] = []
    for h in hits:
        if h.doc_id not in seen:
            seen.append(h.doc_id)
    return seen


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--questions", default=str(ROOT / "data" / "eval" / "questions.jsonl"))
    parser.add_argument("--k", type=int, default=8, help="chunks retrieved per question")
    parser.add_argument("--with-llm", action="store_true", help="also generate answers and check key facts")
    parser.add_argument("--out", help="write per-question results as JSON")
    args = parser.parse_args()

    items = [json.loads(line) for line in Path(args.questions).read_text(encoding="utf-8").splitlines() if line.strip()]
    rag = RagPipeline()
    results = []
    table = Table(title=f"Retrieval eval ({len(items)} questions, embeddings: {rag.embedder.model})")
    for col in ("#", "question", "expected", "top docs", "rank"):
        table.add_column(col, overflow="fold")
    if args.with_llm:
        table.add_column("facts")

    for i, item in enumerate(items, 1):
        hits = rag.retrieve(item["question"], k=args.k, min_score=-1)
        docs = ranked_doc_ids(hits)
        expected = item["expected_doc_ids"]
        rank = next((r for r, d in enumerate(docs, 1) if d in expected), None)
        row = {"question": item["question"], "expected": expected, "retrieved": docs[:5], "rank": rank}
        cells = [str(i), item["question"], ", ".join(expected) or "(none: out of scope)", ", ".join(docs[:3]),
                 str(rank or "-") if expected else "n/a"]
        if args.with_llm:
            answer = rag.llm.complete(rag.build_messages(item["question"], hits[:5]))
            facts = item.get("must_include", [])
            found = [f for f in facts if f.lower() in answer.lower()]
            cited = any(f"[{d}]" in answer for d in expected)
            row.update(answer=answer, facts_found=found, facts_total=len(facts), cited_expected=cited)
            cells.append(f"{len(found)}/{len(facts)}{' ✓cite' if cited else ''}")
        results.append(row)
        table.add_row(*cells)

    console.print(table)
    # Out-of-scope questions (no expected docs) only test refusal, not retrieval.
    positives = [r for r in results if r["expected"]]
    n = len(positives)
    ranks = [r["rank"] for r in positives]
    summary = {
        "questions": len(results),
        "retrieval_questions": n,
        "hit@1": sum(1 for r in ranks if r and r <= 1) / n,
        "hit@3": sum(1 for r in ranks if r and r <= 3) / n,
        "hit@5": sum(1 for r in ranks if r and r <= 5) / n,
        "mrr": sum(1 / r for r in ranks if r) / n,
    }
    if args.with_llm:
        total = sum(r["facts_total"] for r in results) or 1
        summary["fact_recall"] = sum(len(r["facts_found"]) for r in results) / total
        summary["citation_rate"] = sum(1 for r in positives if r["cited_expected"]) / n
    console.print({k: round(v, 3) if isinstance(v, float) else v for k, v in summary.items()})
    if args.out:
        Path(args.out).write_text(json.dumps({"summary": summary, "results": results}, indent=2), encoding="utf-8")
        console.print(f"Saved to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
