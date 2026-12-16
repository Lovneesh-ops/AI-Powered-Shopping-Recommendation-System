
import math
import re
from collections import Counter, defaultdict


TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


class ShoppingRecommender:
    def __init__(self, products):
        self.products = products
        self.documents = []
        for p in products:
            text = " ".join([
                p["name"], p["category"], p["description"], p["tags"]
            ])
            self.documents.append(tokenize(text))
        self.idf = self._calculate_idf()
        self.product_vectors = [self._vectorise(tokens) for tokens in self.documents]

    def _calculate_idf(self):
        document_frequency = defaultdict(int)
        total = len(self.documents)
        for tokens in self.documents:
            for term in set(tokens):
                document_frequency[term] += 1
        return {
            term: math.log((1 + total) / (1 + count)) + 1
            for term, count in document_frequency.items()
        }

    def _vectorise(self, tokens):
        counts = Counter(tokens)
        length = len(tokens) or 1
        return {
            term: (count / length) * self.idf.get(term, 0.0)
            for term, count in counts.items()
        }

    @staticmethod
    def _cosine(vector_a, vector_b):
        if not vector_a or not vector_b:
            return 0.0
        dot = sum(value * vector_b.get(term, 0.0)
                  for term, value in vector_a.items())
        norm_a = math.sqrt(sum(v * v for v in vector_a.values()))
        norm_b = math.sqrt(sum(v * v for v in vector_b.values()))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def recommend(self, categories=None, keywords=None, max_price=None, top_n=5):
        categories = categories or []
        keywords = keywords or []
        profile_terms = []
        for category in categories:
            profile_terms.extend(tokenize(category))
        for keyword in keywords:
            profile_terms.extend(tokenize(keyword))

        # A non-empty profile is required to make personalised recommendations.
        if not profile_terms:
            return []

        profile_vector = self._vectorise(profile_terms)
        results = []
        for product, vector in zip(self.products, self.product_vectors):
            if max_price is not None and product["price"] > max_price:
                continue
            score = self._cosine(profile_vector, vector)

            category_match = any(
                category.casefold() == product["category"].casefold()
                for category in categories
            )
            # Category agreement is a small transparent preference boost.
            if category_match:
                score = min(1.0, score + 0.15)

            if score > 0:
                reasons = []
                if category_match:
                    reasons.append("matches a preferred category")
                matching_words = sorted(set(profile_terms).intersection(
                    set(self.documents[self.products.index(product)])
                ))
                if matching_words:
                    reasons.append("shares interests: " + ", ".join(matching_words[:4]))
                if max_price is not None:
                    reasons.append("within your budget")
                results.append({
                    **product,
                    "score": score,
                    "reason": "; ".join(reasons) or "similar product content"
                })

        results.sort(key=lambda item: (item["score"], -item["price"]), reverse=True)
        return results[:max(0, top_n)]
