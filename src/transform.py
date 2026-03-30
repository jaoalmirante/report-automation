"""Data transformation and metric enrichment using pandas."""

import pandas as pd

def enrich_revenue(df):
    """Add derived metrics to the revenue DataFrame.

    Added Metrics:
        - paid_rate: percentage of revenue actually received
        - overdue_rate: percentage in default
        - pending_rate: percentage still open
        - mom_growth: month-over-month gross revenue growth (%)
        - cum_revenue: cumulative gross revenue over the period
    Args:
        df: DataFrame retorned by revenue_by_month.sql.
    Returns:
        Original DataFrame with the derived columns added.
    """
    df = df.copy()
    df["month"] = pd.to_datetime(df["month"])

    df["paid_rate"] = (df["paid_revenue"] / df["gross_revenue"]).round(4)
    df["overdue_rate"] = (df["overdue_amount"] / df["gross_revenue"]).round(4)
    df["pending_rate"] = (df["pending_amount"] / df["gross_revenue"]).round(4)

    df["mom_growth"] = df["gross_revenue"].pct_change().round(4)
    df["cum_revenue"] = df["gross_revenue"].cumsum().round(2)

    return df


def compute_summary(df) -> dict:
    """Return high-level KPIs from the enriched DataFrame.
    Args:
        df: DataFrame already processed by enrich_revenue().

    Returns:
        Dictionary with executive metrics for the period.
    """
    best_idx = df["gross_revenue"].idxmax()
    worst_idx = df["gross_revenue"].idxmin()

    return {
        "total_gross_revenue": round(df["gross_revenue"].sum(), 2),
        "total_paid_revenue": round(df["paid_revenue"].sum(), 2),
        "total_overdue": round(df["overdue_amount"].sum(), 2),
        "avg_monthly_revenue": round(df["gross_revenue"].mean(), 2),
        "avg_paid_rate": round(df["paid_rate"].mean(), 4),
        "avg_overdue_rate": round(df["overdue_rate"].mean(), 4),
        "best_month": df.loc[best_idx, "month"].strftime("%Y-%m"),
        "worst_month": df.loc[worst_idx, "month"].strftime("%Y-%m"),
        "best_month_revenue": round(df.loc[best_idx, "gross_revenue"], 2),
        "worst_month_revenue": round(df.loc[worst_idx, "gross_revenue"], 2),
        "months_analyzed": len(df)
    }

def format_revenue_for_report(df: pd.DataFrame) -> pd.DataFrame:
    """Prepares the revenue DataFrame for display in Excel.
    
    Converts data types, renames columns, and formats values for
    human readability — without affecting the original analytical DataFrame.

    Args:
        df: DataFrame enriched by enrich_revenue().

    Returns:
        DataFrame ready to be written to the report.
    """
    display = df.copy()

    display["month"] = display["month"].dt.strftime("%b/%Y")

    display["paid_rate"] = (display["paid_rate"] * 100).round(1)
    display["overdue_rate"] = (display["overdue_rate"] * 100).round(1)
    display["mom_growth"] = (display["mom_growth"] * 100).round(1)

    display = display.rename(columns={
        "month": "Mês",
        "total_invoices": "Notas",
        "gross_revenue": "Receita Bruta (R$)",
        "paid_revenue": "Recebido (R$)",
        "overdue_amount": "Inadimplente (R$)",
        "pending_amount": "Pendente (R$)",
        "paid_rate": "% Pago",
        "overdue_rate": "% Inadimp.",
        "pending_rate": "% Pendente",
        "mom_growth": "Cresc. MoM (%)",
        "cum_revenue": "Acumulado (R$)"
    })
    return display

def format_clients_for_report(df: pd.DataFrame) -> pd.DataFrame:
    """Prepares the top clients DataFrame for display in Excel."""
    display = df.copy()

    display = display.rename(columns={
        "client": "Cliente",
        "segment": "Segmento",
        "city": "Cidade",
        "state": "UF",
        "invoice_count": "Notas Pagas",
        "total_billed": "Total Recebido (R$)",
        "avg_ticket": "Ticket Médio (R$)",
        "first_invoice": "Primeira Nota",
        "last_invoice": "Última Nota"
})
    
    return display