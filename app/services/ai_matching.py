
import logging
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


logger = logging.getLogger(__name__)

# Multilingual model supports English, Hindi and Marathi text.
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

_embedding_model = None
_model_load_attempted = False


# --------------------------------------------------
# 1. LOAD SEMANTIC AI MODEL
# --------------------------------------------------

def get_embedding_model():
    """
    Load Sentence Transformer model once.
    If unavailable, the system uses TF-IDF fallback.
    """

    global _embedding_model, _model_load_attempted

    if _model_load_attempted:
        return _embedding_model

    _model_load_attempted = True

    try:
        from sentence_transformers import SentenceTransformer

        _embedding_model = SentenceTransformer(MODEL_NAME)

        logger.info("Semantic AI model loaded successfully.")

    except Exception as error:
        logger.warning(
            "Semantic model unavailable. Using TF-IDF fallback: %s",
            error
        )

        _embedding_model = None

    return _embedding_model


# --------------------------------------------------
# 2. CLEAN TEXT
# --------------------------------------------------

def clean_text(value):
    if value is None:
        return ""

    return " ".join(str(value).lower().strip().split())


# --------------------------------------------------
# 3. TF-IDF TEXT SIMILARITY
# --------------------------------------------------

def calculate_tfidf_similarity(text1, text2):
    """
    Calculate traditional NLP similarity.
    Returns a value between 0 and 1.
    """

    text1 = clean_text(text1)
    text2 = clean_text(text2)

    if not text1 or not text2:
        return 0.0

    if text1 == text2:
        return 1.0

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        vectors = vectorizer.fit_transform([text1, text2])

        score = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return float(score)

    except ValueError:
        return 0.0


# --------------------------------------------------
# 4. SEMANTIC AI SIMILARITY
# --------------------------------------------------

def calculate_semantic_similarity(text1, text2):
    """
    Compare meaning instead of only matching words.

    Uses Sentence Transformers when available.
    Falls back to TF-IDF if model loading or inference fails.
    """

    text1 = clean_text(text1)
    text2 = clean_text(text2)

    if not text1 or not text2:
        return 0.0

    if text1 == text2:
        return 1.0

    model = get_embedding_model()

    if model is None:
        return calculate_tfidf_similarity(text1, text2)

    try:
        embeddings = model.encode(
            [text1, text2],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        score = cosine_similarity(
            embeddings[0:1],
            embeddings[1:2]
        )[0][0]

        # Normalize cosine similarity to 0-1.
        return float(max(0.0, min(1.0, score)))

    except Exception as error:
        logger.warning(
            "Semantic inference failed. Using TF-IDF: %s",
            error
        )

        return calculate_tfidf_similarity(text1, text2)


# --------------------------------------------------
# 5. AGE SIMILARITY
# --------------------------------------------------

def calculate_age_similarity(age1, age2):
    """
    Compare reported ages.
    """

    if age1 is None or age2 is None:
        return 0.0

    try:
        difference = abs(float(age1) - float(age2))

    except (ValueError, TypeError):
        return 0.0

    if difference == 0:
        return 1.0

    elif difference <= 1:
        return 0.7

    elif difference <= 2:
        return 0.4

    return 0.0


# --------------------------------------------------
# 6. GENDER SIMILARITY
# --------------------------------------------------

def calculate_gender_similarity(gender1, gender2):
    gender1 = clean_text(gender1)
    gender2 = clean_text(gender2)

    if not gender1 or not gender2:
        return 0.0

    return 1.0 if gender1 == gender2 else 0.0


# --------------------------------------------------
# 7. LOCATION SIMILARITY
# --------------------------------------------------

def calculate_location_similarity(location1, location2):
    """
    Compare missing and found report locations.
    """

    location1 = clean_text(location1)
    location2 = clean_text(location2)

    if not location1 or not location2:
        return 0.0

    if location1 == location2:
        return 1.0

    return calculate_tfidf_similarity(location1, location2)


# --------------------------------------------------
# 8. MAIN AI MATCHING ENGINE
# --------------------------------------------------

def calculate_ai_match(missing_child, found_child):
    """
    Compare a Missing report with a Found report.

    Returns:
        Similarity ranking score between 0 and 100.

    IMPORTANT:
        This is a candidate-ranking score.
        It is NOT a probability or identity confirmation.
    """

    # Get report descriptions
    missing_description = getattr(
        missing_child, "description", None
    )

    found_description = getattr(
        found_child, "description", None
    )

    # 1. Semantic text comparison
    text_score = calculate_semantic_similarity(
        missing_description,
        found_description
    )

    # 2. Age comparison
    age_score = calculate_age_similarity(
        getattr(missing_child, "age", None),
        getattr(found_child, "age", None)
    )

    # 3. Gender comparison
    gender_score = calculate_gender_similarity(
        getattr(missing_child, "gender", None),
        getattr(found_child, "gender", None)
    )

    # 4. Location comparison
    location_score = calculate_location_similarity(
        getattr(missing_child, "last_seen_location", None),
        getattr(found_child, "last_seen_location", None)
    )

    # 5. Weighted calculation
    final_score = (
        (text_score * 0.50)
        + (age_score * 0.25)
        + (gender_score * 0.15)
        + (location_score * 0.10)
    )

    # Convert to percentage
    final_score = final_score * 100

    return round(
        max(0.0, min(100.0, final_score)),
        2
    )


# --------------------------------------------------
# 9. MATCH LABEL
# --------------------------------------------------

def get_match_label(score):
    """
    Generate a similarity category.
    """

    try:
        score = float(score)

    except (ValueError, TypeError):
        return "Low Similarity"

    if score >= 75:
        return "High Similarity"

    elif score >= 45:
        return "Moderate Similarity"

    return "Low Similarity"


# --------------------------------------------------
# 10. MATCH DETAILS
# --------------------------------------------------

def get_match_details(missing_child, found_child):
    """
    Return individual comparison scores for debugging
    and admin review.
    """

    text_score = calculate_semantic_similarity(
        getattr(missing_child, "description", None),
        getattr(found_child, "description", None)
    )

    age_score = calculate_age_similarity(
        getattr(missing_child, "age", None),
        getattr(found_child, "age", None)
    )

    gender_score = calculate_gender_similarity(
        getattr(missing_child, "gender", None),
        getattr(found_child, "gender", None)
    )

    location_score = calculate_location_similarity(
        getattr(missing_child, "last_seen_location", None),
        getattr(found_child, "last_seen_location", None)
    )

    final_score = calculate_ai_match(
        missing_child,
        found_child
    )

    return {
        "similarity_score": final_score,
        "match_label": get_match_label(final_score),
        "details": {
            "description_similarity": round(text_score * 100, 2),
            "age_similarity": round(age_score * 100, 2),
            "gender_similarity": round(gender_score * 100, 2),
            "location_similarity": round(location_score * 100, 2)
        },
        "requires_human_review": True
    }
