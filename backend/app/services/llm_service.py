from __future__ import annotations

import logging
import re
import requests

from app.config import settings

MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"
logger = logging.getLogger(__name__)


def _simple_fallback_answer(question: str, context_chunks: list[str]) -> str:
    if not context_chunks:
        return "I could not find the answer in the document."

    flat = " ".join(context_chunks)
    sentences = re.split(r"(?<=[.!?])\s+|\n+", flat)
    q = question.lower()
    compact_sentences = [" ".join(s.split()) for s in sentences if " ".join(s.split())]

    match = re.search(r"what\s+is\s+([a-z0-9\-\s]+)\??", q)
    if match:
        subject = match.group(1).strip()
        if subject:
            related = [s for s in compact_sentences if subject in s.lower()]
            if related:
                return related[0]

    # Better fallback for project-related questions when LLM call fails.
    if any(token in q for token in ("project", "worked on", "work on", "built")):
        keywords = {"project", "built", "developed", "implemented", "platform", "system"}
        matches = []
        for sentence in sentences:
            s = " ".join(sentence.split())
            if not s:
                continue
            if any(k in s.lower() for k in keywords):
                matches.append(s)
            if len(matches) >= 6:
                break

        if matches:
            bullets = "\n".join(f"- {item}" for item in matches)
            return f"Projects and build work found in the uploaded content:\n{bullets}"

    compact = " ".join(flat.split())
    return compact[:900] + ("..." if len(compact) > 900 else "")


def _simple_fallback_summary(text: str) -> str:
    compact = " ".join(text.split())
    if len(compact) <= 900:
        return compact
    return compact[:900] + "..."


def _call_mistral(messages: list[dict], temperature: float = 0.2, max_tokens: int | None = None) -> str:
    if not settings.MISTRAL_API_KEY or settings.MISTRAL_API_KEY.startswith("replace_with_"):
        raise RuntimeError("Missing MISTRAL_API_KEY")

    headers = {
        "Authorization": f"Bearer {settings.MISTRAL_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.MISTRAL_MODEL,
        "messages": messages,
        "temperature": temperature,
    }
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens

    response = requests.post(MISTRAL_API_URL, headers=headers, json=payload, timeout=40)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def generate_answer(question: str, context_chunks: list[str]) -> str:
    if not context_chunks:
        return "I could not find the answer in the document."

    numbered_context = "\n".join(f"[{idx + 1}] {chunk}" for idx, chunk in enumerate(context_chunks))
    prompt = (
        "Use only the provided context chunks. Do not add external facts.\n"
        "If answer is unavailable, reply exactly: I could not find the answer in the document.\n"
        "When user asks for a list (for example projects, skills, achievements), return concise bullet points.\n"
        "Write clean, human-readable, grammatically correct output.\n"
        "Do not paste raw context. Do not include unrelated details.\n"
        "Be complete but concise, and include only requested information.\n\n"
        f"Question:\n{question}\n\n"
        f"Context Chunks:\n{numbered_context}"
    )

    messages = [
        {"role": "system", "content": "You are a strict document QA assistant."},
        {"role": "user", "content": prompt},
    ]

    try:
        return _call_mistral(
            messages,
            temperature=0.0,
            max_tokens=settings.LLM_MAX_TOKENS,
        )
    except Exception as exc:
        logger.warning("LLM chat call failed; using fallback answer. Error: %s", exc)
        return _simple_fallback_answer(question, context_chunks)


def summarize_text(text: str) -> str:
    if not text.strip():
        return "No content available to summarize."

    prompt = (
        "Summarize the uploaded content in clear, grammatically correct English.\n"
        "Output format:\n"
        "1) 5-8 concise bullet points\n"
        "2) one short concluding paragraph\n"
        "Keep only important information and remove repetition.\n\n"
        f"Content:\n{text[:12000]}"
    )
    messages = [
        {"role": "system", "content": "You summarize technical and general documents."},
        {"role": "user", "content": prompt},
    ]

    try:
        return _call_mistral(
            messages,
            temperature=0.1,
            max_tokens=settings.SUMMARY_MAX_TOKENS,
        )
    except Exception as exc:
        logger.warning("LLM summary call failed; using fallback summary. Error: %s", exc)
        return _simple_fallback_summary(text)
