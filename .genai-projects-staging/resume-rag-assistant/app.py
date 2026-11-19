"""Streamlit interface for the local résumé RAG assistant."""

from __future__ import annotations

import json
import os
import urllib.request
from io import BytesIO

import streamlit as st
from pypdf import PdfReader

from resume_rag import LocalRetriever, chunk_text


def extract_pdf(content: bytes) -> str:
    reader = PdfReader(BytesIO(content))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def ask_ollama(question: str, contexts: list[str]) -> str:
    base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    context = "\n\n---\n\n".join(contexts)
    prompt = (
        "Answer the question using only the resume context below. "
        "If the answer is not present, say that clearly. Keep the answer concise.\n\n"
        f"Resume context:\n{context}\n\nQuestion: {question}"
    )
    payload = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False}).encode()
    request = urllib.request.Request(
        f"{base_url}/api/chat", data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.loads(response.read())["message"]["content"]


st.set_page_config(page_title="Resume RAG Assistant", page_icon="📄")
st.title("Resume RAG Assistant")
st.caption("Ask grounded questions about a résumé using a local Ollama model.")

uploaded = st.file_uploader("Upload a résumé", type=["pdf"])
question = st.text_input("Question", placeholder="What backend technologies has this candidate used?")

if st.button("Ask", type="primary", disabled=not uploaded or not question):
    try:
        text = extract_pdf(uploaded.getvalue())
        results = LocalRetriever(chunk_text(text)).search(question)
        if not results:
            st.warning("No relevant résumé content was found.")
        else:
            answer = ask_ollama(question, [result.text for result in results])
            st.subheader("Answer")
            st.write(answer)
            with st.expander("Sources"):
                for number, result in enumerate(results, start=1):
                    st.markdown(f"**Passage {number}**")
                    st.write(result.text)
    except Exception as error:
        st.error(f"Unable to answer: {error}")
