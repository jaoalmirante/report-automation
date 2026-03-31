"""Integration tests for the database access layer."""

import pytest
from pathlib import Path
from src.db import run_query, load_all

DB_PATH = "data/database.db"

@pytest.mark.skipif(
    not Path(DB_PATH).exists(),
    reason="Banco de dados não encontrado — execute python -m src.seed primeiro"
)
class TestLoadAll:
    def test_retorna_quatro_dataframes(self):
        data = load_all(DB_PATH)
        assert set(data.keys()) == {"revenue", "clients", "overdue", "payments"}
    
    def test_revenue_tem_48_meses(self):
        data = load_all(DB_PATH)
        assert len(data["revenue"]) == 48
    
    def test_clients_tem_10_linhas(self):
        data = load_all(DB_PATH)
        assert len(data["clients"]) == 10

    def test_nenhum_dataframe_vazio(self):
        data = load_all(DB_PATH)
        for name, df in data.items():
            assert len(df) > 0, f"DataFrame vazio: '{name}'"

def test_query_inexistente_levanta_file_not_found():
    with pytest.raises(FileNotFoundError):
        run_query(DB_PATH, "nao_existe.sql")