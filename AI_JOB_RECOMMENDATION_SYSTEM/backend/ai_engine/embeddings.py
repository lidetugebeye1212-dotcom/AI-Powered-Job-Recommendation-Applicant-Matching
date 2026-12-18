import math
from collections import Counter


def compute_tf(tokens: list[str]) -> dict[str, float]:
    """Compute normalized term frequency for a token list."""
    if not tokens:
        return {}
    counts = Counter(tokens)
    total = len(tokens)
    return {term: count / total for term, count in counts.items()}


def compute_tfidf_vectors(
    tokens_a: list[str], tokens_b: list[str]
) -> tuple[dict[str, float], dict[str, float]]:
    """Compute deterministic TF-IDF vectors for two documents."""
    if not tokens_a or not tokens_b:
        return {}, {}

    tf_a = compute_tf(tokens_a)
    tf_b = compute_tf(tokens_b)
    vocab = set(tf_a.keys()) | set(tf_b.keys())

    vec_a = {}
    vec_b = {}
    for term in vocab:
        df = (1 if term in tf_a else 0) + (1 if term in tf_b else 0)
        # Smooth IDF across the 2-document pair
        idf = math.log((1 + 2) / (1 + df)) + 1.0
        if term in tf_a:
            vec_a[term] = tf_a[term] * idf
        if term in tf_b:
            vec_b[term] = tf_b[term] * idf

    return vec_a, vec_b
