import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import logging
from sqlalchemy.orm import Session
from app import models
from app.services.scoring import compute_cluster_momentum

logger = logging.getLogger(__name__)

TARGET_CLUSTER_SIZE = 6
MIN_CLUSTERS = 2
MAX_CLUSTERS = 12
MIN_ITEMS_TO_CLUSTER = 4


def _determine_n_clusters(n_items: int) -> int:
    """Scale cluster count with corpus size so clusters stay a meaningful size
    instead of forcing a fixed count that falls apart as items accumulate."""
    return max(MIN_CLUSTERS, min(MAX_CLUSTERS, n_items // TARGET_CLUSTER_SIZE))


def cluster_items(db: Session):
    """Re-cluster the full item pool using TF-IDF + KMeans.

    Re-clustering everything each run (instead of only newly-ingested items)
    keeps clusters coherent as the corpus grows, rather than scattering each
    ingest batch into its own handful of tiny leftover clusters.
    """
    items = db.query(models.Item).all()

    if len(items) < MIN_ITEMS_TO_CLUSTER:
        logger.info(f"Not enough items to cluster ({len(items)}), need at least {MIN_ITEMS_TO_CLUSTER}")
        return []

    n_clusters = min(_determine_n_clusters(len(items)), len(items))

    # Clear previous clustering so the whole pool re-clusters coherently
    db.execute(models.cluster_items.delete())
    db.query(models.Cluster).delete()
    db.flush()

    texts = [f"{item.title} {item.content}" for item in items]
    
    # Vectorize
    vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
    X = vectorizer.fit_transform(texts)
    
    # Cluster
    km = KMeans(n_clusters=min(n_clusters, len(items)), random_state=42)
    labels = km.fit_predict(X)
    
    # For each cluster, create a Cluster record and associate items
    clusters = []
    for label in set(labels):
        cluster_items_indices = [i for i, l in enumerate(labels) if l == label]
        cluster_texts = [texts[i] for i in cluster_items_indices]
        
        # Find representative topic: use item with highest TF-IDF similarity to centroid
        cluster_X = X[cluster_items_indices]
        centroid = km.cluster_centers_[label]
        similarities = cosine_similarity(cluster_X, centroid.reshape(1, -1)).flatten()
        best_idx = cluster_items_indices[np.argmax(similarities)]
        topic = items[best_idx].title[:100]  # placeholder topic
        
        # Create cluster
        cluster = models.Cluster(topic=topic, momentum=0.0)
        db.add(cluster)
        db.flush()
        
        # Associate items using the association table
        for idx in cluster_items_indices:
            stmt = models.cluster_items.insert().values(
                cluster_id=cluster.id,
                item_id=items[idx].id
            )
            db.execute(stmt)
        
        clusters.append(cluster)
    
    db.commit()
    return clusters

def calculate_momentum(db: Session):
    """Update momentum for clusters: recency-weighted engagement, normalised 0-100."""
    clusters = db.query(models.Cluster).all()
    momentum_by_id = compute_cluster_momentum(clusters)
    for cluster in clusters:
        cluster.momentum = momentum_by_id.get(cluster.id, 0.0)
    db.commit()