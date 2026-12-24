"""Read a messy shop export and turn it into one clean sales table."""

import csv
import io
import re
from dataclasses import dataclass, field

import pandas as pd

MAX_ROWS = 300_000

FIELDS = {
    "date": "Sale date",
    "product": "Product name",
    "quantity": "Quantity sold",
    "amount": "Price or amount",
    "cost": "Cost per unit",
    "category": "Category",
    "stock": "Stock left",
    "customer": "Customer name or phone",
    "bill": "Bill number",
}
REQUIRED = ("date", "product", "quantity", "amount")

# Earlier names win when several columns could match.
ALIASES = {
    "date": ["date", "sale date", "bill date", "invoice date", "order date", "voucher date", "txn date"],
    "product": ["product", "product name", "item", "item name", "particulars", "description", "medicine", "article"],
    "quantity": ["quantity", "qty", "units", "qty sold", "quantity sold", "units sold", "pcs", "nos"],
    "amount": ["selling price", "sale price", "unit price", "price", "rate", "mrp",
               "total", "amount", "line total", "net amount", "total amount", "sales", "value"],
    "cost": ["cost", "cost price", "unit cost", "purchase price", "purchase rate", "buying price", "cp"],
    "category": ["category", "group", "department", "product category", "item group", "type"],
    "stock": ["stock", "stock left", "closing stock", "current stock", "stock on hand", "balance qty"],
    "customer": ["customer", "customer name", "customer phone", "phone", "mobile", "party", "party name", "buyer"],
    "bill": ["bill no", "bill number", "invoice no", "invoice number", "invoice", "bill", "order id", "voucher no"],
}
LINE_TOTAL_NAMES = {"total", "amount", "line total", "net amount", "total amount", "sales", "value"}
WALK_IN = {"", "cash", "walk in", "walkin", "walk in customer", "cash sale", "na", "n a", "none", "nan", "-"}


class FileProblem(Exception):
    """A problem the shop owner can fix; the message is shown as is."""


@dataclass
class CleanResult:
    sales: pd.DataFrame
    total_rows: int
    notes: list[str] = field(default_factory=list)


def _norm(name) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(name).lower()).strip()


_KNOWN = {alias for names in ALIASES.values() for alias in names}


def _read_grid(data: bytes, filename: str) -> pd.DataFrame:
    name = filename.lower()
    if name.endswith((".xlsx", ".xlsm")):
        return pd.read_excel(io.BytesIO(data), header=None, dtype=object, nrows=MAX_ROWS + 50)
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            text = data.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise FileProblem("This file's text could not be read. Save it again as Excel (.xlsx) and upload that.")
    try:
        delimiter = csv.Sniffer().sniff(text[:20_000], delimiters=",;\t|").delimiter
    except csv.Error:
        delimiter = ","
    rows = [r for _, r in zip(range(MAX_ROWS + 50), csv.reader(io.StringIO(text), delimiter=delimiter))]
    return pd.DataFrame(rows, dtype=object)


def read_table(data: bytes, filename: str) -> pd.DataFrame:
    """Read CSV/Excel. Skips title rows above the header, as billing exports often have them."""
    try:
        grid = _read_grid(data, filename)
    except FileProblem:
        raise
    except Exception as exc:
        raise FileProblem("This file could not be opened. Save it as .xlsx or .csv and try again.") from exc
    grid = grid.dropna(how="all")
    if len(grid) < 2:
        raise FileProblem("This file has no sales rows. It needs a header row and at least one sale.")
    if len(grid) > MAX_ROWS:
        raise FileProblem(f"This file has more than {MAX_ROWS:,} rows. Upload a shorter period.")

    scores = [sum(_norm(v) in _KNOWN for v in row) for row in grid.head(15).itertuples(index=False)]
    best = max(range(len(scores)), key=lambda i: scores[i])
    header = best if scores[best] >= 2 else 0

    names, seen = [], {}
    for i, value in enumerate(grid.iloc[header]):
        label = str(value).strip() if pd.notna(value) and str(value).strip() else f"Column {i + 1}"
        seen[label] = seen.get(label, 0) + 1
        names.append(label if seen[label] == 1 else f"{label} ({seen[label]})")
    table = grid.iloc[header + 1:].reset_index(drop=True)
    table.columns = names
    if table.empty:
        raise FileProblem("This file has a header but no sales rows under it.")
    return table


def guess_columns(table: pd.DataFrame) -> dict[str, str | None]:
    normed = {_norm(c): c for c in reversed(table.columns)}
    guess, used = {}, set()
    for f, names in ALIASES.items():
        guess[f] = next((normed[n] for n in names if n in normed and normed[n] not in used), None)
        used.add(guess[f])
    return guess


def looks_like_line_total(column: str | None) -> bool:
    return column is not None and _norm(column) in LINE_TOTAL_NAMES


def to_number(series: pd.Series) -> pd.Series:
    """Handles ₹1,25,000.50 / Rs. 40 / (120) / 12 pcs."""
    text = series.astype("string").str.strip()
    negative = text.str.match(r"^\(.*\)$").fillna(False) | text.str.contains(r"^\D*-\s*\D*\d", regex=True).fillna(False)
    digits = text.str.replace(",", "", regex=False).str.extract(r"(\d+(?:\.\d+)?|\.\d+)")[0]
    number = pd.to_numeric(digits, errors="coerce").astype("float64")
    return number.where(~negative.astype(bool), -number)


def guess_day_first(series: pd.Series) -> bool:
    """Indian files are day first; switch only when the data proves otherwise."""
    parts = series.astype("string").str.extract(r"^\s*(\d{1,2})[/\-.](\d{1,2})[/\-.]\d{2,4}").dropna().astype(int)
    if parts.empty:
        return True
    return not ((parts[1] > 12).any() and not (parts[0] > 12).any())


def to_date(series: pd.Series, day_first: bool = True) -> pd.Series:
    text = series.astype("string").str.strip()
    iso = text.str.match(r"^\d{4}-\d{1,2}-\d{1,2}").fillna(False).astype(bool)
    out = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
    if iso.any():
        out[iso] = pd.to_datetime(text[iso].str.slice(0, 10), errors="coerce", format="%Y-%m-%d")
    rest = ~iso & text.str.contains(r"\d.*[/\-. ].*\d", regex=True).fillna(False).astype(bool)
    if rest.any():
        out[rest] = pd.to_datetime(text[rest], errors="coerce", dayfirst=day_first, format="mixed")
    return out.dt.normalize()


def _plural(n: int, word: str) -> str:
    return f"{n:,} {word}" + ("" if n == 1 else "s")


def clean(table: pd.DataFrame, columns: dict[str, str | None], *, amount_is_total: bool,
          day_first: bool = True) -> CleanResult:
    missing = [FIELDS[f] for f in REQUIRED if not columns.get(f)]
    if missing:
        raise FileProblem("Choose a column for: " + ", ".join(missing) + ".")
    chosen = [c for c in columns.values() if c]
    if len(chosen) != len(set(chosen)):
        raise FileProblem("The same column is chosen twice. Pick a different column for each field.")

    def text(f):
        s = table[columns[f]].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
        return s.mask(s == "")

    df = pd.DataFrame({
        "date": to_date(table[columns["date"]], day_first),
        "product": text("product"),
        "quantity": to_number(table[columns["quantity"]]),
        "amount": to_number(table[columns["amount"]]),
    })
    for f in ("cost", "stock"):
        df[f] = to_number(table[columns[f]]) if columns.get(f) else float("nan")
    for f in ("category", "bill", "customer"):
        df[f] = text(f) if columns.get(f) else pd.Series(pd.NA, index=df.index, dtype="string")

    notes = []
    bad = df[["date", "product", "quantity", "amount"]].isna().any(axis=1) | (df["quantity"] == 0)
    if bad.any():
        notes.append(f"Skipped {_plural(int(bad.sum()), 'row')} with no valid date, product, quantity or price "
                     "(this includes total rows).")
    df = df[~bad].copy()
    if df.empty:
        raise FileProblem("No usable sales rows were found. Check that each column is matched correctly.")

    future = df["date"] > pd.Timestamp.now().normalize() + pd.Timedelta(days=1)
    if future.any():
        notes.append(f"{_plural(int(future.sum()), 'row')} have a future date. Check the date format.")

    # Quantity and amount must agree on whether a row is a return.
    is_return = (df["quantity"] < 0) | (df["amount"] < 0)
    df["quantity"] = df["quantity"].abs().where(~is_return, -df["quantity"].abs())
    amount = df["amount"].abs()
    df["revenue"] = amount.where(~is_return, -amount) if amount_is_total else amount * df["quantity"]
    if is_return.any():
        notes.append(f"{_plural(int(is_return.sum()), 'return')} subtracted from sales.")

    df["cost"] = df["cost"].where(df["cost"] > 0)
    if columns.get("cost"):
        gaps = int(df["cost"].isna().sum())
        if gaps:
            notes.append(f"{_plural(gaps, 'row')} have no cost, so they are left out of profit.")
    df["profit"] = df["revenue"] - df["cost"] * df["quantity"]

    # "amul butter" and "Amul Butter" are one product: keep the commonest spelling.
    for f in ("product", "category"):
        key = df[f].str.casefold()
        label = df.groupby(key)[f].agg(lambda s: s.value_counts().index[0])
        merged = df[f].nunique() - len(label)
        if merged and f == "product":
            notes.append(f"Merged {_plural(int(merged), 'product name')} that differed only in capitals.")
        df[f] = key.map(label.astype("object")).astype("string")
    df["category"] = df["category"].fillna("Uncategorised")

    # Replace names and phone numbers with codes; the originals are not kept.
    who = df["customer"].str.casefold().str.replace(r"[^\w]+", " ", regex=True).str.strip()
    who = who.mask(who.isin(WALK_IN))
    codes, _ = pd.factorize(who)
    df["customer"] = pd.Series(
        [f"Customer {c + 1}" if c >= 0 else None for c in codes], index=df.index, dtype="object")

    repeated = int(df.duplicated().sum())
    if repeated:
        notes.append(f"{_plural(repeated, 'row')} repeat an earlier row exactly. They are counted; "
                     "check that the file does not list the same sales twice.")
    keep = ["date", "product", "category", "quantity", "revenue", "cost", "profit", "stock", "customer", "bill"]
    sales = df[keep].sort_values("date", kind="stable").reset_index(drop=True)
    for c in ("product", "category", "bill"):
        sales[c] = sales[c].astype("object").where(sales[c].notna(), None)
    return CleanResult(sales=sales, total_rows=len(table), notes=notes)
