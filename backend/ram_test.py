import time
import numpy as np
import psutil
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

proc = psutil.Process()
rss_mb = lambda: proc.memory_info().rss / (1024 * 1024)

base_mb = rss_mb()
answers = [
    f"Student {i} explains that neural networks learn layered representations from training examples using gradient descent and loss minimization."
    for i in range(50)
]

t0 = time.perf_counter()
vec = TfidfVectorizer(stop_words="english")
mat = vec.fit_transform(answers)
sim = cosine_similarity(mat)
elapsed = time.perf_counter() - t0
peak_mb = rss_mb()

print(f"Baseline RSS: {base_mb:.1f} MB | Peak RSS: {peak_mb:.1f} MB | Delta: +{peak_mb - base_mb:.1f} MB")
print(f"50 answers ({sim.shape}) processed in {elapsed:.3f}s")