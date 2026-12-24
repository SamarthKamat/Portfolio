"""Things the owner takes away: an Excel report and a WhatsApp message."""

import io

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

RUPEE = "[>=10000000]₹##\\,##\\,##\\,##0;[>=100000]₹##\\,##\\,##0;₹##,##0"


def _safe(value):
    """Stop text from a file being run as a formula when the report is opened."""
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return None
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    if isinstance(value, str) and value[:1] in "=+-@\t\r":
        return "'" + value
    return value


def _sheet(book, title, frame, formats):
    ws = book.create_sheet(title)
    ws.append(list(frame.columns))
    for row in frame.astype(object).itertuples(index=False):
        ws.append([_safe(v) for v in row])
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1B64BE")
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    for i, name in enumerate(frame.columns, 1):
        longest = max([len(str(name))] + [len(str(v)) for v in frame[name].head(200)])
        ws.column_dimensions[get_column_letter(i)].width = min(max(12, longest + 2), 60)
        if name in formats:
            for cell in ws[get_column_letter(i)][1:]:
                cell.number_format = formats[name]
    return ws


def excel(sheets: dict[str, pd.DataFrame], formats: dict[str, str]) -> bytes:
    book = Workbook()
    book.remove(book.active)
    for title, frame in sheets.items():
        _sheet(book, title, frame, formats)
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def whatsapp(period: str, lines: list[tuple[str, str]], actions) -> str:
    text = [f"*Sales report* ({period})", ""]
    text += [f"{label}: *{value}*" for label, value in lines]
    if actions:
        text += ["", "*Do this first*"]
        text += [f"{i}. {a.title} ({a.value} {a.value_label})" for i, a in enumerate(actions, 1)]
    return "\n".join(text)
