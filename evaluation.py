from recommendation import ShoppingRecommender


def precision_recall_at_k(recommended_ids, relevant_ids, k):
    recommended = recommended_ids[:k]
    relevant = set(relevant_ids)
    if not recommended:
        return 0.0, 0.0
    hits = len(set(recommended).intersection(relevant))
    precision = hits / len(recommended)
    recall = hits / len(relevant) if relevant else 0.0
    return precision, recall


def run_demo_evaluation(products):
    engine = ShoppingRecommender(products)
    # Illustrative relevance labels for this supplied sample catalogue.
    test_cases = [
        (["Electronics"], ["wireless", "audio"], {"P001", "P002", "P003"}),
        (["Books"], ["learning", "programming"], {"P007", "P008"}),
        (["Fitness"], ["exercise", "training"], {"P010", "P011"}),
    ]
    precisions, recalls = [], []
    for categories, keywords, relevant in test_cases:
        results = engine.recommend(categories, keywords, top_n=5)
        ids = [item["product_id"] for item in results]
        precision, recall = precision_recall_at_k(ids, relevant, 5)
        precisions.append(precision)
        recalls.append(recall)
    return {
        "Mean Precision@5": sum(precisions) / len(precisions),
        "Mean Recall@5": sum(recalls) / len(recalls),
    }
