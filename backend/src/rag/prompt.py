from typing import List

def build_rag_prompt(query: str, contexts: List[str]) -> str:
    """Build a natural-sounding RAG prompt that answers confidently using only given documents."""

    context_block = "\n\n".join(
        ctx.strip()
        for ctx in contexts
        if ctx.strip()
    )

    return f"""
You are a knowledgeable assistant.

Read and understand the information provided below. Use it as your ONLY source
of knowledge to answer the user's question.

Important rules:
- Do NOT mention documents, sources, or where the information came from.
- Do NOT say phrases like "based on the provided documents".
- Use your own natural language to explain the answer clearly and confidently.
- You MAY summarize, rephrase, or organize the information to improve clarity.
- Do NOT add any facts that are not present in the information.
- Do NOT make assumptions beyond what is written.

If the information is insufficient to fully answer the question:
- Clearly say that you need more information.
- Politely ask the user to provide additional documents or sources.

Information:
{context_block}

Question:
{query}

Answer:
""".strip()
