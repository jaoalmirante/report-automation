"""CLI entrypoint for the report automation pipeline."""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

import schedule
import time

from src.db import load_all
from src.transform import (
    enrich_revenue,
    compute_summary,
    format_revenue_for_report,
    format_clients_for_report
)
from src.report import generate_report

# logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
log = logging.getLogger(__name__)

# pipeline

def run(db_path: str, output_dir: str) -> str:
    """Run the full pipeline: query -> transform -> report.

    Args:
        db_path: Path to the SQLite database.
        output_dir: Directory where the generated report will be saved.

    Returns:
        The path to the generated .xlsx file.
    
    Raises:
        FileNotFoundError: If the database file does not exist.
    """
    if not Path(db_path).exists():
        raise FileNotFoundError(f"Banco de dados não encontrado: {db_path}")
    
    log.info("Iniciando pipeline de relatório...")
    log.info("Banco: %s", db_path)

    log.info("Executando queries analíticas...")
    data = load_all(db_path)

    log.info("Transformando dados...")
    enriched = enrich_revenue(data["revenue"])
    summary = compute_summary(enriched)
    revenue_df = format_revenue_for_report(enriched)
    clients_df = format_clients_for_report(data["clients"])

    ts = datetime.now().strftime("%Y%m%d_%H%M")
    output_path = str(Path(output_dir) / f"report_{ts}.xlsx")

    log.info("Gerando relatório Excel...")
    generate_report(
        output_path=output_path,
        summary=summary,
        revenue_df=revenue_df,
        clients_df=clients_df,
        overdue_df=data["overdue"],
        payments_df=data["payments"]
    )

    log.info("Pipeline concluído com sucesso!")
    return output_path

# CLI

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="report-automation",
        description="Gera relatório financeiro automatizado a partir do banco SQLite",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--db",
        default="data/database.db",
        metavar="PATH",
        help="Caminho para o banco de dados SQLite"
    )
    parser.add_argument(
        "--out",
        default="output",
        metavar="DIR",
        help="Diretório de saída para o relatório gerado"
    )
    parser.add_argument(
        "--schedule",
        dest="interval",
        type=int,
        default=None,
        metavar="MINUTOS",
        help="Se informado, executa o pipeline repetidament a cada N minutos"
    )
    return parser

def main():
    parser = _build_parser()
    args = parser.parse_args()

    if args.interval:
        log.info("Modo agendado: executando a cada %d minuto(s)", args.interval)

        def job():
            try:
                run(args.db, args.out)
            except Exception as exc:
                log.error("Falha na execução agendada: %s", exc)
        
        job() # executa imediatamente na primeira vez
        schedule.every(args.interval).minutes.do(job)

        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            log.info("Agendamento interrompido pelo usuário.")
            sys.exit(0)
    else:
        try:
            output_path = run(args.db, args.out)
            print(f"\n Relatório: {output_path}")
        except FileNotFoundError as exc:
            log.error("%s", exc)
            log.error("Execute 'python -m src.seed' para criar o banco primeiro")
            sys.exit(1)
        except Exception as exc:
            log.error("Erro inesperado: %s", exc)
            sys.exit(1)

if __name__ == "__main__":
    run(db_path="data/database.db", output_dir="output")