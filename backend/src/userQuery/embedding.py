from sentence_transformers import SentenceTransformer


model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_query(userQuery:str):
    if not userQuery:
        return {
            "status":"success",
            "message":"can u give the query first",
        }
    else:
        userQuery_embedding = model.encode(userQuery)
        return {
            "message":"Query embedded successfully",
            "embedding":userQuery_embedding.tolist()
        }