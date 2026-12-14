"""Excel export helpers with consistent formatting across reports."""
from __future__ import annotations

from pathlib import Path

import pandas as pd


def format_excel_workbook(writer, max_width: int = 60):
    """Freeze header, add autofilter, size columns, percent-format rate columns."""
    for sheet_name in writer.sheets:
        ws = writer.sheets[sheet_name]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

        for column_cells in ws.columns:
            max_length = 0
            col_letter = column_cells[0].column_letter
            header = str(ws.cell(row=1, column=column_cells[0].column).value or "").lower()

            for cell in column_cells[:200]:
                value = "" if cell.value is None else str(cell.value)
                max_length = max(max_length, len(value))
                if "er_by" in header or header.endswith("_pct") or header == "er":
                    cell.number_format = "0.00%"

            ws.column_dimensions[col_letter].width = min(max(max_length + 2, 10), max_width)


def export_report_excel(output_path, sheets: dict):
    """Export multiple DataFrames to Excel with consistent formatting."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for sheet_name, df in sheets.items():
            if isinstance(df, pd.DataFrame):
                df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
        format_excel_workbook(writer)
    print(f"Excel exported to: {output_path}")
    return output_path
