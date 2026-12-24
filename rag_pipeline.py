from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from model_router import route_prompt


class SimpleVectorStore:
    """In-memory TF-IDF vector retriever for grounded RAG pipelines."""

    def __init__(self, documents: list[dict]):
        """
        documents: list of dicts with keys 'id', 'title', and 'content'
        """
        self.documents = documents
        self.vectorizer = TfidfVectorizer(stop_words="english")
        corpus = [f"{doc['title']} {doc['content']}" for doc in documents]
        self.doc_vectors = self.vectorizer.fit_transform(corpus)

    def retrieve(self, query: str, top_k: int = 2, min_score: float = 0.05) -> list[dict]:
        """Returns the top_k most relevant documents above min_score."""
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.doc_vectors).flatten()

        ranked_indices = scores.argsort()[::-1]
        results = []
        for idx in ranked_indices[:top_k]:
            score = float(scores[idx])
            if score >= min_score:
                doc = self.documents[idx].copy()
                doc["similarity_score"] = round(score, 4)
                results.append(doc)
        return results


def answer_with_rag(
    user_query: str,
    store: SimpleVectorStore,
    provider: str = "ollama",
    model: str | None = None,
) -> dict:
    """Retrieves grounded context, builds a citation-enforced prompt, and routes safely."""
    retrieved_docs = store.retrieve(user_query, top_k=2)

    if not retrieved_docs:
        return {
            "status": "NO_CONTEXT",
            "query": user_query,
            "sources": [],
            "response": "Insufficient verified context to answer safely without hallucinating.",
        }

    context_blocks = "\n\n".join(
        f"[{doc['id']}] ({doc['title']}): {doc['content']}" for doc in retrieved_docs
    )

    grounded_prompt = (
        "You are a strict AI Security assistant. Answer the question using ONLY the verified "
        "sources below. Cite source IDs like [DOC-1] in your answer. If the sources do not "
        "contain the answer, say 'Insufficient context.'\n\n"
        f"VERIFIED SOURCES:\n{context_blocks}\n\n"
        f"QUESTION: {user_query}"
    )

    routed = route_prompt(grounded_prompt, provider=provider, model=model)
    routed["sources"] = [
        {"id": d["id"], "title": d["title"], "score": d["similarity_score"]}
        for d in retrieved_docs
    ]
    return routed
