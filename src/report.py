"""Excel report generation using openpyxl."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import(
    Alignment,
    Border,
    Font,
    PatternFill,
    Side
)
from openpyxl.utils.dataframe import dataframe_to_rows

import pandas as pd

# paleta de cores
BLUE_DARK   = "1F4E79"
BLUE_MID    = "2E75B6"
BLUE_LIGHT  = "BDD7EE"
BLUE_PALE   = "DEEAF1"
WHITE       = "FFFFFF"
GRAY_LIGHT  = "F2F2F2"
GRAY_MID    = "D6DCE4"
RED_LIGHT   = "FCE4D6"
GREEN_LIGHT = "E2EFDA"
FONT_DARK   = "1A1A2E"


def _header_style(cell, bg: str = BLUE_DARK, fg: str = WHITE, size: int = 11) -> None:
    cell.fill = PatternFill("solid", fgColor=bg)
    cell.font = Font(color=fg, bold=True, size=size, name="Calibri")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

def _body_style(cell, bg: str = WHITE, bold: bool = False) -> None:
    cell.fill = PatternFill("solid", fgColor=bg)
    cell.font = Font(color=FONT_DARK, bold=bold, size=10, name="Calibri")
    cell.alignment = Alignment(horizontal="center", vertical="center")

def _thin_border() -> Border:
    thin = Side(style="thin", color=GRAY_MID)
    return Border(left=thin, right=thin, top=thin, bottom=thin)

def _autofit_columns(ws, min_width: int = 10, max_width: int = 40) -> None:
    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=0)
        ws.column_dimensions[col[0].column_letter].width = min(
            max(max_len + 4, min_width), max_width
        )

def _write_dataframe(ws, df: pd.DataFrame, start_row: int = 1) -> int:
    """Writes the DataFrame to the worksheet and returns the row after the last data entry."""
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), start_row):
        for c_idx, value in enumerate(row, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            cell.border = _thin_border()
            if r_idx == start_row:
                _header_style(cell)
            else:
                bg = GRAY_LIGHT if r_idx % 2 == 0 else WHITE
                _body_style(cell, bg=bg)
    return start_row + len(df)

# resumo

def _build_summary_sheet(ws, summary: dict, revenue_df: pd.DataFrame) -> None:
    ws.title = "Resumo"
    ws.sheet_view.showGridLines = False

    # titulo
    ws.merge_cells("A1:F1")
    title_cell = ws["A1"]
    title_cell.value = "Relatório Financeiro - Visão Executiva"
    title_cell.fill = PatternFill("solid", fgColor=BLUE_DARK)
    title_cell.font = Font(color=WHITE, bold=True, size=14, name="Calibri")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    # subtitulo com data de geração
    ws.merge_cells("A2:F2")
    sub = ws["A2"]
    sub.value = f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
    sub.font = Font(color=BLUE_MID, italic=True, size=10, name="Calibri")
    sub.alignment = Alignment(horizontal="center", vertical="center")

    # KPI cards (colunas, a partir da linha 4)
    kpis = [
        ("Receita Bruta Total", f"R$ {summary['total_gross_revenue']:,.2f}"),
        ("Receita Recebida", f"R$ {summary['total_paid_revenue']:,.2f}"),
        ("Total Inadimplente", f"R$ {summary['total_overdue']:,.2f}"),
        ("Média Mensal", f"R$ {summary['avg_monthly_revenue']:,.2f}"),
        ("Taxa Média de Receb.", f"{summary['avg_paid_rate']*100:.1f}%"),
        ("Taxa Méd. Inadimpl.", f"{summary['avg_overdue_rate']*100:.1f}%"),
        ("Melhor Mês", f"{summary['best_month']} - R$ {summary['best_month_revenue']:,.2f}"),
        ("Pior Mês", f"{summary['worst_month']} - R$ {summary['worst_month_revenue']:,.2f}"),
        ("Meses Analisados", str(summary['months_analyzed']))
    ]

    for i, (label, value) in enumerate(kpis):
        row = 4 + i
        label_cell = ws.cell(row=row, column=1, value=label)
        label_cell.fill = PatternFill("solid", fgColor=BLUE_PALE)
        label_cell.font = Font(color=FONT_DARK, bold=True, size=10, name="Calibri")
        label_cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        label_cell.border = _thin_border()

        value_cell = ws.cell(row=row, column=2, value=value)
        value_cell.font = Font(color=FONT_DARK, size=10, name="Calibri")
        value_cell.alignment = Alignment(horizontal="right", vertical="center")
        value_cell.border = _thin_border()
        ws.row_dimensions[row].height = 18
    
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 36

    # gráfico de barras - receita bruta mensal
    chart = BarChart()
    chart.type = "col"
    chart.title = "Receita Bruta Mensal (R$)"
    chart.y_axis.title = "Valor (R$)"
    chart.x_axis.title = "Mês"
    chart.style = 10
    chart.width = 20
    chart.height = 12
    chart.grouping = "clustered"

    # dados do gráfico vem de uma area auxiliar oculta na própria aba
    # mês + receita a partir da coluna D (fora da área visível dos KPIs)
    ws.cell(row=4, column=4, value="Mês")
    ws.cell(row=4, column=5, value="Receita Bruta (R$)")
    for i, row_data in enumerate(
        zip(revenue_df["Mês"], revenue_df["Receita Bruta (R$)"]), start=5
    ):
        ws.cell(row=i, column=4, value=row_data[0])
        ws.cell(row=i, column=5, value=row_data[1])

    n_rows = len(revenue_df)
    data = Reference(ws, min_col=5, min_row=4, max_row=4 + n_rows)
    cats = Reference(ws, min_col=4, min_row=5, max_row=4 + n_rows)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)

    # oculta as coluna auxiliares
    ws.column_dimensions["D"].hidden = True
    ws.column_dimensions["E"].hidden = True

    ws.add_chart(chart, "D4")

# aba receita mensal
def _build_revenue_sheet(ws, df: pd.DataFrame) -> None:
    ws.title = "Receita Mensal"
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"
    _write_dataframe(ws, df)
    _autofit_columns(ws)

# aba top clientes
def _build_clients_sheet(ws, df: pd.DataFrame) -> None:
    ws.title = "Top Clientes"
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"
    last_row = _write_dataframe(ws, df)

    # destaque para o primeiro colocado
    for col in range(1, len(df.columns) + 1):
        cell = ws.cell(row=2, column=col)
        cell.fill = PatternFill("solid", fgColor=BLUE_LIGHT)
        cell.font = Font(color=BLUE_DARK, bold=True, size=10, name="Calibri")
    
    _autofit_columns(ws)

# aba de inadimplência
def _build_overdue_sheet(
        ws,
        overdue_df: pd.DataFrame,
        payments_df: pd.DataFrame
) -> None:
    ws.title = "Inadimplência"
    ws.sheet_view.showGridLines = False

    # tabela de inadimplência por segmento
    overdue_renamed = overdue_df.rename(columns={
        "segment": "Segmento",
        "overdue_count": "Qtd. Notas",
        "overdue_amount": "Valor Inadimplente (R$)",
        "pct_of_total_overdue": "% do Total"
    })
    last_row = _write_dataframe(ws, overdue_renamed, start_row=1)

    # espaço entre as tabelas
    ws.cell(row=last_row + 1, column=1, value="Distribuição de Métodos de Pagamento")
    ws.cell(row=last_row + 1, column=1).font = Font(
        color=BLUE_DARK, bold=True, size=11, name="Calibri"
    )

    # tabela de metodos de pagamento
    payments_renamed = payments_df.rename(columns={
        "method":         "Método",
        "payment_count":  "Qtd. Pagamentos",
        "total_amount":   "Valor Total (R$)",
        "pct":            "% do Total",
    })
    _write_dataframe(ws, payments_renamed, start_row=last_row + 2)

    # grafico de pizza - metodos de pagamento
    pie = PieChart()
    pie.title = "Métodos de Pagamento"
    pie.style = 10
    pie.width = 14
    pie.height = 10

    data_start = last_row + 3
    data_end = data_start + len(payments_df) - 1
    data = Reference(ws, min_col=3, min_row=data_start - 1, max_row=data_end)
    cats = Reference(ws, min_col=1, min_row=data_start, max_row=data_end)
    pie.add_data(data, titles_from_data=True)
    pie.set_categories(cats)
    ws.add_chart(pie, "F2")

    _autofit_columns(ws)

# Entrypoint
def generate_report(
        output_path: str,
        summary: dict,
        revenue_df: pd.DataFrame,
        clients_df: pd.DataFrame,
        overdue_df: pd.DataFrame,
        payments_df: pd.DataFrame
) -> None:
    """Write formatted .xlsx report with 4 formatted sheets.
    
        Args:
        - output_path: Destination path of the .xlsx file.
        - summary: Dictionary of KPIs returned by compute_summary().
        - revenue_df: DataFrame formatted by format_revenue_for_report().
        - clients_df: DataFrame formatted by format_clients_for_report().
        - overdue_df: Raw DataFrame from overdue_summary.sql.
        - payments_df: Raw DataFrame from payment_methods.sql.
    """
    wb = openpyxl.Workbook()

    _build_summary_sheet(wb.active, summary, revenue_df)

    _build_revenue_sheet(wb.create_sheet(), revenue_df)
    _build_clients_sheet(wb.create_sheet(), clients_df)
    _build_overdue_sheet(wb.create_sheet(), overdue_df, payments_df)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)
    print(f"✔ Relatório salvo em {output_path}")