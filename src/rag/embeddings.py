"""
Dense Semantic Embedding Engine
================================
AI-Powered IT Incident Detection & Autonomous Resolution System
"""

import sys
import site
from pathlib import Path
from typing import List
import numpy as np

# Ensure all site-packages (including user-installed packages) are in sys.path
for p in site.getsitepackages() + [site.getusersitepackages()]:
    if p and p not in sys.path:
        sys.path.insert(0, p)

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.preprocessing import normalize
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False


class LocalDenseEmbedder:
    """
    Zero-dependency, local dense semantic embedding engine using LSA (Latent Semantic Analysis)
    with graceful pure-numpy fallback.
    Produces normalized D-dimensional continuous embedding vectors for semantic cosine similarity search.
    """
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        self.is_fitted = False
        if HAS_SKLEARN:
            self.vectorizer = TfidfVectorizer(
                max_features=2500,
                ngram_range=(1, 2),
                stop_words="english",
                sublinear_tf=True
            )
            self.svd = TruncatedSVD(n_components=embedding_dim, random_state=42)
        else:
            self.vocab = {}
            self.projection_matrix = None

    def fit(self, texts: List[str]):
        """Fits the vocabulary and semantic projection matrix on the corpus."""
        if HAS_SKLEARN:
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            actual_dim = min(self.embedding_dim, tfidf_matrix.shape[1] - 1)
            if actual_dim != self.embedding_dim:
                self.embedding_dim = max(1, actual_dim)
                self.svd = TruncatedSVD(n_components=self.embedding_dim, random_state=42)
            self.svd.fit(tfidf_matrix)
        else:
            # Pure-Python / NumPy Fallback
            words = set()
            for t in texts:
                for w in t.lower().split():
                    words.add(w)
            self.vocab = {w: i for i, w in enumerate(sorted(words)[:2500])}
            np.random.seed(42)
            self.projection_matrix = np.random.randn(len(self.vocab), self.embedding_dim)

        self.is_fitted = True
        return self

    def embed_documents(self, texts: List[str]) -> np.ndarray:
        """Transforms a list of texts into normalized dense embedding vectors."""
        if not self.is_fitted:
            raise ValueError("Embedder must be fitted on corpus before embedding documents!")
        
        if HAS_SKLEARN:
            tfidf_matrix = self.vectorizer.transform(texts)
            dense_vectors = self.svd.transform(tfidf_matrix)
            normalized_vectors = normalize(dense_vectors, norm="l2")
            return normalized_vectors
        else:
            # Pure-Python TF-IDF Embedding
            vectors = []
            for t in texts:
                vec = np.zeros(len(self.vocab), dtype=np.float32)
                tokens = t.lower().split()
                for token in tokens:
                    if token in self.vocab:
                        vec[self.vocab[token]] += 1.0
                if len(tokens) > 0:
                    vec /= len(tokens)
                dense = np.dot(vec, self.projection_matrix)
                norm = np.linalg.norm(dense)
                if norm > 1e-8:
                    dense /= norm
                vectors.append(dense)
            return np.array(vectors, dtype=np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        """Transforms a single query string into a normalized dense embedding vector."""
        return self.embed_documents([query])[0]
