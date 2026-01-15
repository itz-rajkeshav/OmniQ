from typing import List, Dict, Any
from src.rag.prompt import build_rag_prompt
from utils.reRank import rerank_result, ReRank
from src.userQuery.ai_handler import call_groq
from db.QDRANT.qdrant_client import search_similar
from src.userQuery.embedding import embed_query


async def rag_pipeline(
    query: str,
    user_id: str,
    top_k_search: int = 10,
    top_k_rerank: int = 3,
    max_tokens: int = 1000,
    source_type: str = None
) -> Dict[str, Any]:
    try:
        embedding_result = embed_query(query)
        
        if "embedding" not in embedding_result:
            return {
                "status": "error",
                "message": "Failed to generate query embedding",
                "error": embedding_result.get("message", "Unknown error")
            }
        
        query_vector = embedding_result["embedding"]
        
        try:
            search_results = search_similar(
                user_id=user_id,
                user_query_vector=query_vector,
                limit=top_k_search,
                source_type=source_type
            )
            
            if not search_results:
                source_msg = f" of type '{source_type}'" if source_type else ""
                return {
                    "status": "error",
                    "message": f"No documents{source_msg} found in your knowledge base. Please upload documents first.",
                    "answer": f"I couldn't find any relevant documents{source_msg} to answer your question. Please upload some documents first."
                }
            
        except Exception as search_error:
            return {
                "status": "error",
                "message": f"Search failed: {str(search_error)}",
                "answer": "Unable to search your knowledge base. The collection might not exist yet."
            }
        
        documents_to_rerank = [result["text"] for result in search_results]
        rerank_request = ReRank(
            query=query,
            document=documents_to_rerank,
            top_k=top_k_rerank
        )
        
        rerank_response = await rerank_result(rerank_request)
        # if 
        # ...
        # else
        reranked_docs = rerank_response["reranked_results"]
        top_contexts = [doc["document"] for doc in reranked_docs]
        
        rag_prompt = build_rag_prompt(query=query, contexts=top_contexts)
        ai_response = await call_groq(prompt=rag_prompt, max_retries=3)
        
        if isinstance(ai_response, dict) and ai_response.get("status") == "error":
            return {
                "status": "error",
                "message": "AI service error",
                "error": ai_response.get("message"),
                "contexts_found": len(top_contexts)
            }
        
        return {
            "status": "success",
            "answer": ai_response,
            "metadata": {
                "query": query,
                "user_id": user_id,
                "total_documents_searched": len(search_results),
                "documents_used": len(top_contexts),
                "rerank_applied": rerank_response["status"] == "success"
            },
            "contexts": [
                {
                    "text": doc["document"],
                    "rerank_score": doc["score"],
                    "index": idx
                }
                for idx, doc in enumerate(reranked_docs)
            ],
            "sources": [
                {
                    "source_id": result["source_id"],
                    "chunk_index": result["chunk_index"],
                    "similarity_score": result["score"]
                }
                for result in search_results[:top_k_rerank]
            ]
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": "RAG pipeline failed",
            "error": str(e),
            "answer": "I encountered an error while processing your question. Please try again."
        }