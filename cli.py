"""OnCall Copilot command-line interface.

    python cli.py ping "Say hello"                 # LLM client smoke test (no RAG)
    python cli.py embed "checkout 5xx errors"      # embeddings client smoke test
    python cli.py search "pgbouncer pool exhausted" --type runbook
    python cli.py ask "How do I fail over payments to Adyen?"
    python cli.py ask "..." --no-rag              # same question, plain LLM (for comparison)
    python cli.py chat                             # multi-turn chat with follow-up support
    python cli.py stats
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from rich.console import Console  # noqa: E402
from rich.markdown import Markdown  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.table import Table  # noqa: E402

from oncall_rag.rag import RagPipeline, RagResult  # noqa: E402

console = Console()


def print_hits(hits) -> None:
    table = Table(title="Retrieved context", show_lines=False)
    for col in ("score", "doc", "type", "section", "preview"):
        table.add_column(col, overflow="fold")
    for h in hits:
        preview = " ".join(h.content.split())[:90]
        table.add_row(f"{h.score:.3f}", h.doc_id, h.doc_type, h.heading, preview)
    console.print(table)


def retrieval_kwargs(args) -> dict:
    return {"k": args.k, "doc_types": args.type or None, "services": args.service or None}


def stream_result(rag: RagPipeline, result: RagResult, show_context: bool) -> None:
    if show_context:
        console.print(f"[dim]search query:[/dim] {result.search_query}")
        print_hits(result.hits)
    console.print("[bold green]Answer:[/bold green]")
    for delta in rag.stream_answer(result):
        console.print(delta, end="", markup=False, highlight=False)
    console.print()
    sources = sorted({f"{h.doc_id} ({h.source_path})" for h in result.hits})
    if sources:
        console.print(Panel("\n".join(sources), title="Sources", border_style="dim"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("ping", help="plain LLM request/response")
    p.add_argument("prompt")
    p = sub.add_parser("embed", help="embed a text and show the vector")
    p.add_argument("text")
    sub.add_parser("stats", help="show what is stored in the vector DB")
    for name in ("search", "ask", "chat"):
        p = sub.add_parser(name)
        if name != "chat":
            p.add_argument("query")
        p.add_argument("-k", type=int, default=None, help="number of chunks to retrieve")
        p.add_argument("--type", action="append", choices=["runbook", "postmortem", "service", "policy"])
        p.add_argument("--service", action="append", help="filter by service, e.g. checkout-api")
        if name != "search":
            p.add_argument("--hide-context", action="store_true")
        if name == "ask":
            p.add_argument("--no-rag", action="store_true", help="ask the LLM without retrieval")
    args = parser.parse_args()

    rag = RagPipeline()

    if args.cmd == "ping":
        console.print(Markdown(rag.llm.ask(args.prompt)))
    elif args.cmd == "embed":
        vec = rag.embedder.embed_query(args.text)
        console.print(f"model={rag.embedder.model} dim={len(vec)} first values={[round(x, 4) for x in vec[:8]]}")
    elif args.cmd == "stats":
        console.print(rag.stats())
    elif args.cmd == "search":
        print_hits(rag.retrieve(args.query, min_score=-1, **retrieval_kwargs(args)))
    elif args.cmd == "ask":
        if args.no_rag:
            console.print(Markdown(rag.llm.ask(args.query)))
        else:
            stream_result(rag, rag.prepare(args.query, **retrieval_kwargs(args)), not args.hide_context)
    elif args.cmd == "chat":
        history: list[dict] = []
        console.print("[bold]OnCall Copilot[/bold] — ask about ShopWave incidents. Empty line or 'exit' to quit.")
        while True:
            try:
                question = console.input("[bold cyan]you> [/bold cyan]").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if question.lower() in {"", "exit", "quit"}:
                break
            result = rag.prepare(question, history, **retrieval_kwargs(args))
            stream_result(rag, result, not args.hide_context)
            history += [{"role": "user", "content": question}, {"role": "assistant", "content": result.answer}]
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
