from sentence_transformers import SentenceTransformer # It converts sentences into numerical vectors

MODEL_NAME = "all-MiniLM-L6-v2"

embedding_model = SentenceTransformer(
    MODEL_NAME
)

def generate_embeddings(chunks : list):
    if not chunks:
        return []
    
    chunk_texts = [
        chunk["text"]
        for chunk in chunks
    ]
    
    embeddings  = embedding_model.encode(
        
        chunk_texts,
        convert_to_numpy = True,
        show_progress_bar = True
    )
    
    return embeddings

def generate_query_embedding(
    question: str
):

    query_embedding = embedding_model.encode(
        [question],
        convert_to_numpy=True
    )

    return query_embedding
