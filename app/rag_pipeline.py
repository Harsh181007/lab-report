import json
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

model = SentenceTransformer('all-MiniLM-L6-v2')

# Load medical KB
with open("data/medical_data.json") as f:
    medical_data = json.load(f)

documents = []
for key, val in medical_data.items():
    text = f"{key}: normal {val['normal_range']}, low: {val.get('low','')}, high: {val.get('high','')}"
    documents.append(text)

embeddings = model.encode(documents)
index = faiss.IndexFlatL2(embeddings.shape[1])
index.add(np.array(embeddings))


def retrieve_context(query, k=2):
    q_emb = model.encode([query])
    distances, indices = index.search(np.array(q_emb), k)

    results = [documents[i] for i in indices[0]]
    return "\n".join(results)