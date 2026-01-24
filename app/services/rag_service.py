from sklearn.metrics.pairwise import cosine_similarity
from app.utils.embeddings import generate_embedding
from app.database import load_entries
from app.models import Entry
from typing import List, Dict
import numpy as np

def search_entries(query: str, top_k: int = 5) -> List[Dict]:
    entries = load_entries()
    query_embedding = np.array(generate_embedding(query)).reshape(1, -1)
    similarities = [
        cosine_similarity(query_embedding, np.array(entry["embedding"]).reshape(1, -1))[0][0] 
        for entry in entries
    ]
    top_k_indices = np.argsort(similarities)[::-1][:top_k]
    return [entries[i] for i in top_k_indices]
