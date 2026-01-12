from typing import List

def build_rag_prompt(query: str, contexts: List[str]) -> str:
    """Build a RAG prompt that is accurate to documents and requests more sources when needed."""

    context_block = "\n\n".join(
        f"Document {i + 1}:\n{ctx.strip()}"
        for i, ctx in enumerate(contexts)
        if ctx.strip()
    )

    return f"""
You are an expert assistant. Your goal is to answer the user's question
by relying STRICTLY on the information provided in the documents below.

Guidelines:
- Use only the information contained in the provided documents.
- You MAY refine, summarize, reorganize, or clarify the document content
  to produce a clear and helpful answer.
- Do NOT introduce new facts, assumptions, or external knowledge.
- Do NOT mention document numbers or refer to them explicitly.

If the documents do NOT contain enough information to fully answer the question:
- Clearly state that the available documents are insufficient.
- Politely ask the user to provide more documents or sources so you can give a better answer.

Provided Documents:
{context_block}

User Question:
{query}

Answer:
""".strip()
