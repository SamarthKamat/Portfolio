import io
import sys
from pathlib import Path

import openpyxl
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from shop import actions, ai, analysis, ingest, report  # noqa: E402
from shop.money import inr, inr_short  # noqa: E402


def load(text, *, total=False, **kw):
    table = ingest.read_table(text.encode(), "x.csv")
    return ingest.clean(table, ingest.guess_columns(table), amount_is_total=total, **kw)


def test_rupee_format():
    assert inr(1234567) == "₹12,34,567" and inr(-999) == "-₹999" and inr(100000) == "₹1,00,000"
    assert inr_short(1234567) == "₹12.3L" and inr_short(5000) == "₹5K" and inr_short(99_999) == "₹1L"


def test_messy_numbers():
    s = pd.Series(["₹1,25,000.50", "Rs. 40", "(120)", "-5", "12 pcs", "", None, "abc", 7])
    got = ingest.to_number(s)
    assert got[:5].tolist() == [125000.5, 40, -120, -5, 12] and got[5:8].isna().all() and got[8] == 7


def test_dates_are_day_first_unless_proven_otherwise():
    assert ingest.to_date(pd.Series(["03/04/2026", "2026-04-03", "5-Jan-2026"])).dt.strftime("%Y-%m-%d").tolist() \
        == ["2026-04-03", "2026-04-03", "2026-01-05"]
    assert ingest.guess_day_first(pd.Series(["03/04/2026"]))
    assert not ingest.guess_day_first(pd.Series(["03/04/2026", "12/25/2026"]))


def test_title_rows_total_row_returns_and_case():
    r = load("My Shop,,,\nSales Register,,,\nDate,Item Name,Qty,Rate\n"
             "01/12/2026,Soap,2,40\n02/12/2026,SOAP,1,40\n03/12/2026,Soap,-1,40\nTotal,,2,\n")
    assert r.sales["product"].unique().tolist() == ["Soap"]
    assert r.sales["revenue"].sum() == 80 and r.sales["quantity"].sum() == 2
    assert any("Skipped 1 row " in n for n in r.notes)


def test_line_totals_and_returns_with_negative_amount():
    r = load("Date,Item,Qty,Amount\n01/12/2026,Rice,2,500\n02/12/2026,Rice,1,-250\n", total=True)
    assert r.sales["revenue"].tolist() == [500, -250] and r.sales["quantity"].tolist() == [2, -1]


def test_customer_names_are_removed():
    r = load("Date,Item,Qty,Rate,Customer\n01/12/2026,A,1,10,Asha 9999999999\n02/12/2026,A,1,10,asha 9999999999\n"
             "02/12/2026,A,1,10,Cash\n")
    assert r.sales["customer"].tolist()[:2] == ["Customer 1"] * 2 and pd.isna(r.sales["customer"][2])
    assert "9999999999" not in r.sales.to_csv()


def test_profit_ignores_rows_without_cost():
    s = load("Date,Item,Qty,Rate,Cost\n01/12/2026,A,1,100,60\n01/12/2026,B,1,100,\n").sales
    k = analysis.run(s, "Key numbers", start=s["date"].min(), end=s["date"].max()).iloc[0]
    assert (k["revenue"], k["profit"], k["margin"]) == (200, 40, 0.4)


def test_reorder_and_slow_stock():
    rows = ["Date,Item,Qty,Rate,Cost,Stock"]
    rows += [f"{d:02d}/11/2026,Fast,2,10,6,4" for d in range(1, 31)] + ["01/09/2026,Old,1,100,50,3"]
    stock = analysis.stock_position(load("\n".join(rows)).sales).set_index("product")
    assert stock.loc["Fast", "units_per_day"] == 2 and stock.loc["Fast", "days_left"] == 2
    order = analysis.reorder_list(stock.reset_index(), 10)
    assert order[["product", "order", "order_cost"]].values.tolist() == [["Fast", 16, 96]]
    slow = analysis.slow_list(stock.reset_index(), 45)
    assert slow[["product", "stock_value"]].values.tolist() == [["Old", 150]]


def test_sample_totals_match_pandas():
    table = ingest.read_table((ROOT / "sample/sample_sales.csv").read_bytes(), "s.csv")
    s = ingest.clean(table, ingest.guess_columns(table), amount_is_total=False).sales
    raw = pd.read_csv(ROOT / "sample/sample_sales.csv")
    a, b = s["date"].min(), s["date"].max()
    k = analysis.run(s, "Key numbers", start=a, end=b).iloc[0]
    assert k["revenue"] == pytest.approx((raw["Quantity"] * raw["Selling Price"]).sum())
    assert k["profit"] == pytest.approx((raw["Quantity"] * (raw["Selling Price"] - raw["Cost Price"])).sum())
    for name, grain in (("Products", {}), ("Trend", {"grain": "month"}), ("Categories", {})):
        assert analysis.run(s, name, start=a, end=b, **grain)["revenue"].sum() == pytest.approx(k["revenue"])


def test_bad_files_give_a_clear_message():
    for data, name in ((b"", "a.csv"), (b"not excel", "a.xlsx"), (b"Date,Item,Qty,Rate\n", "a.csv")):
        with pytest.raises(ingest.FileProblem):
            ingest.read_table(data, name)


def test_ai_number_check():
    facts = {"sales": "₹12,34,567", "margin": "14.6%"}
    assert ai.unsupported_numbers("1. Sales ₹12,34,567, margin 14.6%", facts) == []
    assert ai.unsupported_numbers("Sales were ₹13,00,000", facts) == ["1,300,000"]


def test_excel_report_does_not_run_formulas():
    data = report.excel({"P": pd.DataFrame({"Product": ["=1+1", "Soap"], "Sales": [1.0, None]})}, {})
    ws = openpyxl.load_workbook(io.BytesIO(data))["P"]
    assert ws["A2"].value == "'=1+1" and ws["A2"].data_type == "s"


def open_sample():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    next(b for b in app.button if b.label.startswith("Try it")).click().run()
    assert not app.exception
    return app


def test_app_sample_report_and_filters():
    app = open_sample()
    assert any(s.value == "Do this first" for s in app.subheader)
    app.selectbox[0].select("Dairy").run()
    assert not app.exception


@pytest.mark.parametrize("text", [
    "Date,Item,Qty,Rate\n01/12/2026,Soap,1,40\n",
    "Date,Item,Qty,Rate\n01/12/2026,Soap,-1,40\n",
    "Date,Item,Qty,Rate,Customer,Stock\n01/12/2026,<b>x</b>,1,0,Asha,0\n05/12/2026,B,3,10,Asha,\n",
])
def test_app_survives_small_and_odd_files(text):
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    app.session_state["result"] = load(text)
    app.session_state["name"] = "t"
    app.run()
    assert not app.exception


def test_app_matching_page():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    app.session_state["table"] = ingest.read_table(b"Date,Item,Qty,Amount\n01/12/2026,Soap,2,80\n", "x.csv")
    app.session_state["name"] = "x.csv"
    app.run()
    assert app.radio[0].value == "Total for the line"
    next(b for b in app.button if b.label == "Show my report").click().run()
    assert not app.exception and "table" not in app.session_state


def test_ai_flow_flags_invented_numbers(monkeypatch):
    sent = {}

    class Reply:
        ok, status_code = True, 200

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "You sold ₹98,76,543."}]}}]}

    def post(url, **kw):
        sent.update(kw)
        return Reply()

    monkeypatch.setattr(ai.requests, "post", post)
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    app = open_sample()
    next(b for b in app.button if b.label == "Explain my report").click().run()
    assert not app.exception
    assert any("98,76,543" in t.value for t in app.text)
    assert any("9,876,543" in w.value for w in app.warning)
    assert "Customer" not in str(sent["json"])


def test_best_day_needs_four_weeks():
    s = load("Date,Item,Qty,Rate\n01/12/2026,A,1,10\n14/12/2026,A,1,900\n").sales
    a, b = s["date"].min(), s["date"].max()
    got = actions.build(analysis.run(s, "Key numbers", start=a, end=b).iloc[0],
                        analysis.run(s, "Products", start=a, end=b), analysis.stock_position(s),
                        analysis.run(s, "Weekdays", start=a, end=b), period_days=14)
    assert got == []
