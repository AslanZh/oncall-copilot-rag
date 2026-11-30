"""OnCall Copilot web UI (Streamlit).  Run:  streamlit run app/streamlit_app.py"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import streamlit as st  # noqa: E402

from oncall_rag.rag import RagPipeline  # noqa: E402

st.set_page_config(page_title="OnCall Copilot", page_icon="🚨", layout="wide")

EXAMPLES = [
    "Checkout is throwing 5xx errors, what do I check first?",
    "How do I fail over card payments from Stripe to Adyen?",
    "What happened during the Black Friday 2024 outage and what did we change?",
    "Who must be paged for a SEV1 and how fast?",
    "Can I deploy to production on Friday afternoon during the holiday freeze?",
]


@st.cache_resource(show_spinner=False)
def get_pipeline() -> RagPipeline:
    return RagPipeline()


@st.cache_data(ttl=60, show_spinner=False)
def get_stats() -> dict:
    return get_pipeline().stats()


def render_sources(hits, search_query: str | None = None) -> None:
    if not hits:
        st.caption("No documents above the similarity threshold were found.")
        return
    with st.expander(f"📚 Sources ({len({h.doc_id for h in hits})} docs, {len(hits)} chunks)"):
        if search_query:
            st.caption(f"Search query: `{search_query}`")
        for h in hits:
            st.markdown(f"**{h.doc_id}** · {h.title} — *{h.heading}*  \n"
                        f"`{h.doc_type}` · {', '.join(h.services)} · similarity **{h.score:.3f}** · `{h.source_path}`")
            st.text(h.content[:700] + ("…" if len(h.content) > 700 else ""))
            st.divider()


rag = get_pipeline()

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.title("🚨 OnCall Copilot")
    st.caption("RAG over ShopWave runbooks, postmortems, service docs and policies.")
    try:
        stats = get_stats()
        c1, c2 = st.columns(2)
        c1.metric("Documents", stats["documents"])
        c2.metric("Chunks", stats["chunks"])
        st.caption(f"Embeddings: `{stats.get('embedding_model', '?')}` ({stats.get('embedding_dim', '?')}-d)  \n"
                   f"LLM: `{rag.settings.llm_provider}/{rag.settings.llm_model}`")
        all_services = stats["services"]
    except Exception as exc:  # DB down / not ingested yet
        st.error(f"Vector DB unavailable: {exc}")
        all_services = []

    st.subheader("Retrieval")
    doc_types = st.multiselect("Document types", ["runbook", "postmortem", "service", "policy"])
    services = st.multiselect("Services", all_services)
    top_k = st.slider("Top-k chunks", 1, 12, rag.settings.top_k)
    min_score = st.slider("Min similarity", 0.0, 1.0, float(rag.settings.min_score), 0.05)
    use_rag = st.toggle("Use knowledge base (RAG)", value=True,
                        help="Turn off to compare against the plain LLM without retrieval.")

    st.subheader("Try asking")
    for q in EXAMPLES:
        if st.button(q, use_container_width=True):
            st.session_state.pending = q
    if st.button("🧹 Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ------------------------------------------------------------------ chat
st.session_state.setdefault("messages", [])
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("rag"):
            render_sources(msg.get("hits", []), msg.get("search_query"))

question = st.chat_input("Describe the incident or ask a question…") or st.session_state.pop("pending", None)
if question:
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            if use_rag:
                with st.spinner("Searching the knowledge base…"):
                    result = rag.prepare(question, history, k=top_k, min_score=min_score,
                                         doc_types=doc_types or None, services=services or None)
                answer = st.write_stream(rag.stream_answer(result))
                render_sources(result.hits, result.search_query)
                st.session_state.messages.append({"role": "assistant", "content": answer, "rag": True,
                                                  "hits": result.hits, "search_query": result.search_query})
            else:
                answer = st.write_stream(rag.llm.stream(history + [{"role": "user", "content": question}]))
                st.caption("⚠️ Plain LLM answer — no knowledge base used.")
                st.session_state.messages.append({"role": "assistant", "content": answer, "rag": False})
        except Exception as exc:
            st.error(f"{type(exc).__name__}: {exc}")
