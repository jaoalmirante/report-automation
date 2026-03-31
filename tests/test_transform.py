"""Unit tests for the data transformation module."""

import pandas as pd
import pytest

from src.transform import (
    compute_summary,
    enrich_revenue,
    format_clients_for_report,
    format_revenue_for_report
)


@pytest.fixture
def sample_revenue() -> pd.DataFrame:
    """Minimal DataFrame simulating the output of revenue_by_month.sql."""
    return pd.DataFrame({
        "month": ["2024-01", "2024-02", "2024-03"],
        "total_invoices": [10, 12, 8],
        "gross_revenue": [10_000.0, 20_000.0, 15_000.0],
        "paid_revenue": [8_000.0, 18_000.0, 12_000.0],
        "overdue_amount": [1_500.0, 1_000.0, 2_000.0],
        "pending_amount": [500.0, 1_000.0, 1_000.0]
    })

@pytest.fixture
def enriched(sample_revenue: pd.DataFrame) -> pd.DataFrame:
    return enrich_revenue(sample_revenue)

@pytest.fixture
def sample_clients() -> pd.DataFrame:
    """Minimal DataFrame simulating the output of clients.sql."""
    return pd.DataFrame({
        "client": ["Empresa A", "Empresa B"],
        "segment": ["Tech", "Varejo"],
        "city": ["Recife", "São Paulo"],
        "state": ["PE", "SP"],
        "invoice_count": [5, 3],
        "total_billed": [50_000.0, 20_000.0],
        "avg_ticket": [10_000.0, 6_666.67],
        "first_invoice": ["2024-01-10", "2024-02-05"],
        "last_invoice": ["2024-06-20", "2024-05-18"]
    })

# enrich_revenue

class TestEnrichRevenue:
    def test_retorna_copia_nao_modifica_original(self, sample_revenue):
        original_cols = list(sample_revenue.columns)
        enrich_revenue(sample_revenue)
        assert list(sample_revenue.columns) == original_cols
    
    def test_colunas_derivadas_presentes(self, enriched):
        for col in ("paid_rate", "overdue_rate", "pending_rate", "mom_growth", "cum_revenue"):
            assert col in enriched.columns, f"Coluna ausente: {col}"
    
    def test_month_convertida_para_datetime(self, enriched):
        assert pd.api.types.is_datetime64_any_dtype(enriched["month"])
    
    def test_paid_rate_correto(self, enriched):
        assert enriched["paid_rate"].iloc[0] == pytest.approx(0.8, rel=1e-4)
        assert enriched["paid_rate"].iloc[1] == pytest.approx(0.9, rel=1e-4)
    
    def test_overdue_rate_correto(self, enriched):
        assert enriched["overdue_rate"].iloc[0] == pytest.approx(0.15, rel=1e-4)

    def test_pending_rate_correto(self, enriched):
        assert enriched["pending_rate"].iloc[0] == pytest.approx(0.05, rel=1e-4)

    def test_taxas_somam_um(self, enriched):
        soma = enriched["paid_rate"] + enriched["overdue_rate"] + enriched["pending_rate"]
        assert (soma - 1.0).abs().max() == pytest.approx(0.0, rel=1e-6)
    
    def test_mom_growth_primeiro_mes_nan(self, enriched):
        assert pd.isna(enriched["mom_growth"].iloc[0])
    
    def test_mom_growth_segundo_mes_correto(self, enriched):
        # (20000 - 10000) / 10000 = 1.0 (100%)
        assert enriched["mom_growth"].iloc[1] == pytest.approx(1.0, rel=1e-4)
    
    def test_cum_revenue_monotonica(self, enriched):
        assert enriched["cum_revenue"].is_monotonic_increasing
    
    def test_cum_revenue_ultimo_valor(self, enriched):
        assert enriched["cum_revenue"].iloc[-1] == pytest.approx(45_000.0, rel=1e-4)
    
    def test_taxas_entre_zero_e_um(self, enriched):
        for col in ("paid_rate", "overdue_rate", "pending_rate"):
            assert enriched[col].between(0, 1).all(), f"{col} fora do intervalo [0, 1]"

# compute_summary

class TestComputeSummary:
    def test_chaves_presentes(self, enriched):
        summary = compute_summary(enriched)
        expected = {
            "total_gross_revenue", "total_paid_revenue", "total_overdue",
            "avg_monthly_revenue", "avg_paid_rate", "avg_overdue_rate",
            "best_month", "worst_month", "best_month_revenue",
            "worst_month_revenue", "months_analyzed",
        }
        assert set(summary.keys()) == expected
    
    def test_total_gross_revenue(self, enriched):
        summary = compute_summary(enriched)
        assert summary["total_gross_revenue"] == pytest.approx(45_000.0, rel=1e-4)

    def test__total_paid_revenue(self, enriched):
        summary = compute_summary(enriched)
        assert summary["total_paid_revenue"] == pytest.approx(38_000.0, rel=1e-4)
    
    def test_best_month(self, enriched):
        summary = compute_summary(enriched)
        assert summary["best_month"] == "2024-02"
        assert summary["best_month_revenue"] == pytest.approx(20_000.0, rel=1e-4)
    
    def test_worst_month(self, enriched):
        summary = compute_summary(enriched)
        assert summary["worst_month"] == "2024-01"
        assert summary["worst_month_revenue"] == pytest.approx(10_000.0, rel=1e-4)
    
    def test_months_analyzed(self, enriched):
        summary = compute_summary(enriched)
        assert summary["months_analyzed"] == 3

# format_revenue_for_report

class TestFormatRevenueForReport:
    def test_colunas_em_portugues(self, enriched):
        df = format_revenue_for_report(enriched)
        assert "Mês" in df.columns
        assert "Receita Bruta (R$)" in df.columns
        assert "Cresc. MoM (%)" in df.columns
    
    def test_nenhuma_coluna_em_ingles(self, enriched):
        df = format_revenue_for_report(enriched)
        colunas_originais = {"month", "gross_revenue", "paid_revenue",
                             "overdue_amount", "pending_amount", "mom_growth"}
        assert not colunas_originais.intersection(set(df.columns))
    
    def test_paid_rate_em_percentual(self, enriched):
        df = format_revenue_for_report(enriched)
        # paid_rate era 0.8 → deve virar 80.0
        assert df["% Pago"].iloc[0] == pytest.approx(80.0, rel=1e-2)
    
    def test_month_formatado_como_string(self, enriched):
        df = format_revenue_for_report(enriched)
        assert isinstance(df["Mês"].iloc[0], str)
        assert df["Mês"].iloc[0] == "Jan/2024"
    
    def test_nao_modifica_dataframe_original(self, enriched):
        cols_antes = list(enriched.columns)
        format_revenue_for_report(enriched)
        assert list(enriched.columns) == cols_antes
    
# format_clients_for_report

class TestFormatClientsForReport:
    def test_colunas_em_portugues(self, sample_clients):
        df = format_clients_for_report(sample_clients)
        assert "Cliente" in df.columns
        assert "Total Recebido (R$)" in df.columns
        assert "Ticket Médio (R$)" in df.columns
    
    def test_numero_de_linhas_preservado(self, sample_clients):
        df = format_clients_for_report(sample_clients)
        assert len(df) == len(sample_clients)
    
    def test_nao_modifica_dataframe_original(self, sample_clients):
        cols_antes = list(sample_clients.columns)
        format_clients_for_report(sample_clients)
        assert list(sample_clients.columns) == cols_antes
    
