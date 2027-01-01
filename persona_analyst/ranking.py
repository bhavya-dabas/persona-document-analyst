"""Scores texts against a query with TF-IDF and cosine similarity."""

import re

import snowballstemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

WORD = re.compile(r"[^\W\d_]{2,}")
STEMMER = snowballstemmer.stemmer("english")


def words(text):
    """Lower-case word stems without stop words: "evaluated" and "evaluation" match."""
    found = [w for w in WORD.findall(text.lower()) if w not in ENGLISH_STOP_WORDS]
    return STEMMER.stemWords(found)


def similarity(query, texts):
    """Return one score from 0 to 1 for each text.

    All texts are weighted together, so a word that is rare in the collection
    counts for more than one that appears everywhere.
    """
    if not any(words(text) for text in texts):
        return [0.0] * len(texts)
    vectorizer = TfidfVectorizer(analyzer=words, sublinear_tf=True)
    matrix = vectorizer.fit_transform(texts)
    # Both sides have length 1, so the dot product is the cosine similarity.
    return (matrix @ vectorizer.transform([query]).T).toarray().ravel().tolist()
