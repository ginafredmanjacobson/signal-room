import math
from datetime import datetime

HALF_LIFE_DAYS = 3.0


def recency_weight(published_at: datetime, half_life_days: float = HALF_LIFE_DAYS) -> float:
    """Exponential decay: 1.0 right at publish time, halving every half_life_days."""
    age_days = max((datetime.utcnow() - published_at).total_seconds() / 86400.0, 0.0)
    return math.pow(0.5, age_days / half_life_days)


def item_engagement(item, distinct_source_count: int) -> float:
    """
    Recency-weighted engagement for a single item.
    Reddit items carry a real upvote score. RSS items always have score=0,
    so they fall back to a diversity signal: how many distinct sources are
    covering this cluster, which approximates "how big a story this is".
    """
    base = math.log1p(item.score) if item.score and item.score > 0 else float(distinct_source_count)
    return base * recency_weight(item.published_at)


def raw_cluster_momentum(cluster) -> float:
    """Sum of recency-weighted engagement across a cluster's items."""
    items = cluster.items
    if not items:
        return 0.0
    distinct_source_count = len({item.source_id for item in items})
    return sum(item_engagement(item, distinct_source_count) for item in items)


def normalize_momentum(raw_scores: dict) -> dict:
    """Min-max normalize raw momentum scores to 0-100 across clusters."""
    if not raw_scores:
        return {}
    values = list(raw_scores.values())
    lo, hi = min(values), max(values)
    if hi == lo:
        return {cluster_id: (100.0 if hi > 0 else 0.0) for cluster_id in raw_scores}
    return {
        cluster_id: round((value - lo) / (hi - lo) * 100, 1)
        for cluster_id, value in raw_scores.items()
    }


def compute_cluster_momentum(clusters: list) -> dict:
    """Given Cluster ORM objects, return {cluster_id: momentum in 0-100}."""
    raw_scores = {cluster.id: raw_cluster_momentum(cluster) for cluster in clusters}
    return normalize_momentum(raw_scores)
