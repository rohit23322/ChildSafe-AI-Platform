
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# Multilingual model supporting English, Hindi and Marathi.
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

# Load the model once when this module is imported.
model = SentenceTransformer(MODEL_NAME)


def create_child_text(child):
    """
    Combine useful report fields into searchable text.
    """

    return " ".join([
        str(getattr(child, "child_name", "") or ""),
        str(getattr(child, "age", "") or ""),
        str(getattr(child, "gender", "") or ""),
        str(getattr(child, "last_seen_location", "") or ""),
        str(getattr(child, "description", "") or "")
    ]).strip()


def semantic_search(query, children, limit=10, threshold=0.25):
    """
    Find reports based on semantic similarity.

    Returns possible matches sorted by similarity score.
    Scores are similarity indicators, not identity confidence.
    """

    query = query.strip()

    if not query or not children:
        return []

    child_texts = [
        create_child_text(child)
        for child in children
    ]

    # Convert query and child reports into embeddings.
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    )

    child_embeddings = model.encode(
        child_texts,
        convert_to_numpy=True
    )

    # Calculate cosine similarity.
    scores = cosine_similarity(
        query_embedding,
        child_embeddings
    )[0]

    results = []

    for child, score in zip(children, scores):

        similarity_score = float(score)

        if similarity_score < threshold:
            continue

        results.append({
            "child": child,
            "similarity_score": round(
                similarity_score * 100, 2
            )
        })

    # Highest similarity first.
    results.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return results[:limit]
