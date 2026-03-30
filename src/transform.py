"""Data transformation and metric enrichment using pandas."""

def enrich_revenue(df):
    """Add derived metrics to the revenue DataFrame."""
    raise NotImplementedError

def compute_summary(df) -> dict:
    """Return high-level KPIs from the enriched DataFrame."""
    raise NotImplementedError