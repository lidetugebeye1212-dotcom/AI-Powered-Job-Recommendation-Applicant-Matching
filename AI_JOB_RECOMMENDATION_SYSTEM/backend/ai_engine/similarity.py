import math

from .embeddings import compute_tfidf_vectors
from .text_preprocessing import tokenize


def cosine_similarity(vec_a: dict[str, float], vec_b: dict[str, float]) -> float:
    """Compute cosine similarity between two sparse vectors in [0.0, 1.0]."""
    if not vec_a or not vec_b:
        return 0.0

    common = set(vec_a.keys()) & set(vec_b.keys())
    dot = sum(vec_a[k] * vec_b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def text_similarity(text_a: str, text_b: str) -> float:
    """Compute deterministic TF-IDF cosine similarity between two texts."""
    tokens_a = tokenize(text_a)
    tokens_b = tokenize(text_b)
    vec_a, vec_b = compute_tfidf_vectors(tokens_a, tokens_b)
    return cosine_similarity(vec_a, vec_b)
