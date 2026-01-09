from sentence_transformers import CrossEncoder
from pydantic import BaseModel

class ReRank(BaseModel):
    query:str
    document:list[str]
    top_k:int = 3

reRanker = CrossEncoder("BAAI/bge-reranker-base")

async def rerank_result(req: ReRank):
    try:
        
        pairs = [(req.query,doc) for doc in req.document]

        rerank_results = reRanker.predict(
            pairs,
            show_progress_bar=True,
            batch_size=16,
        )
        reranked_doc = [
            {
                "document":doc,
                "score":float(rerank_results)
            }
            for doc,score in zip(req.document,rerank_results)
        ]
        reranked_doc.sort(key=lambda x:x["score"],reverse=True)

        top_k_results = reranked_doc[:req.top_k]

        return{
            "status":"success",
            "top_K_results":req.top_k,
            "reranked_results":top_k_results
        }
    except Exception as e:
        return{
            "status":"error",
            "message":str(e)
        }