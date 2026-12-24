import os
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import streamlit as st

from shop import actions, ai, analysis, charts, ingest, report, ui
from shop.money import inr

SAMPLE = Path(__file__).parent / "sample" / "sample_sales.csv"
AI_LIMIT = 5  # explanations per visit, to protect the owner's API quota
TEMPLATE = ("Date,Bill No,Customer,Product,Category,Quantity,Selling Price,Cost Price,Stock Left\n"
            "25/12/2026,B101,,Sugar 1kg,Groceries,2,46,42,40\n")

st.set_page_config(page_title="Shop Sales Analyst", page_icon="📊", layout="wide",
                   initial_sidebar_state="collapsed")
st.html(ui.CSS)
state = st.session_state


def setting(name, default=""):
    try:
        return st.secrets.get(name, os.environ.get(name, default))
    except Exception:  # no secrets file
        return os.environ.get(name, default)


def reset():
    for key in list(state.keys()):
        del state[key]


def day(d) -> str:
    return f"{d.day} {d.strftime('%b %Y')}"


# ---------- 1. Upload ----------

def start_page():
    st.html(ui.BRAND)
    left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")
    with left:
        st.html(ui.HERO)
    with right, st.container(border=True, key="card_1"):
        st.subheader("Start with your sales file")
        file = st.file_uploader("Excel or CSV, up to 25 MB", type=["xlsx", "xlsm", "csv"])
        if st.button("Try it with a sample shop", width="stretch"):
            table = ingest.read_table(SAMPLE.read_bytes(), SAMPLE.name)
            state.result = ingest.clean(table, ingest.guess_columns(table), amount_is_total=False)
            state.name = "Sample shop (invented data)"
            st.rerun()
        st.download_button("Download a blank template", TEMPLATE, "sales_template.csv", "text/csv",
                           type="tertiary", icon=":material/download:")
        st.caption("Your file is held in memory for this visit only and is never saved. "
                   "Customer names and phone numbers are replaced with codes.")
        if file:
            try:
                with st.spinner("Reading your file"):
                    state.table = ingest.read_table(file.getvalue(), file.name)
                state.name = file.name
            except ingest.FileProblem as problem:
                st.error(str(problem))
            else:
                st.rerun()


# ---------- 2. Match columns ----------

def match_page():
    table = state.table
    guess = ingest.guess_columns(table)
    st.html(ui.BRAND)
    st.title("Check your columns")
    st.write(f"We matched what we could in **{len(table):,} rows**. Fix anything that looks wrong.")

    none = "Not in my file"
    options = list(table.columns)
    columns = {}
    with st.container(border=True, key="card_2"):
        st.markdown("**Needed**")
        for col, f in zip(st.columns(4), ingest.REQUIRED):
            index = options.index(guess[f]) if guess[f] else None
            columns[f] = col.selectbox(ingest.FIELDS[f], options, index=index, placeholder="Choose a column")
        a, b = st.columns(2)
        total = a.radio("The price column shows", ["Price of one unit", "Total for the line"],
                        index=int(ingest.looks_like_line_total(columns["amount"])), horizontal=True,
                        key=f"price_kind_{columns['amount']}")
        dates = table[columns["date"]] if columns["date"] else None
        first = b.radio("Dates are written", ["Day first (25/12)", "Month first (12/25)"],
                        index=0 if dates is None or ingest.guess_day_first(dates) else 1, horizontal=True,
                        key=f"date_kind_{columns['date']}")
    with st.container(border=True, key="card_3"):
        st.markdown("**Optional: each one adds more advice**")
        helps = {"cost": "Adds profit and margin", "stock": "Adds reorder quantities",
                 "category": "Adds category filter", "customer": "Adds repeat customers", "bill": "Adds bill count"}
        for col, f in zip(st.columns(5), helps):
            index = options.index(guess[f]) + 1 if guess[f] else 0
            pick = col.selectbox(ingest.FIELDS[f], [none] + options, index=index)
            col.caption(helps[f])
            columns[f] = None if pick == none else pick

    ready = all(columns[f] for f in ingest.REQUIRED)
    result = None
    if ready:
        try:
            result = ingest.clean(table, columns, amount_is_total=total.startswith("Total"),
                                  day_first=first.startswith("Day"))
        except ingest.FileProblem as problem:
            st.error(str(problem))
    else:
        st.info("Choose the four needed columns to continue.")
    if result:
        s = result.sales
        st.markdown(f"**Does this look right?** {len(s):,} sales from {day(s['date'].min())} to "
                    f"{day(s['date'].max())}, worth **{inr(s['revenue'].sum())}** in total.")
        show_table(s[["date", "product", "quantity", "revenue"]].head(4), ["revenue"], {
            "date": st.column_config.DateColumn("Date", format="D MMM YYYY"), "product": "Product",
            "quantity": st.column_config.NumberColumn("Quantity", format="%.4g"),
            "revenue": st.column_config.NumberColumn("Sale value")})
    go, back, _ = st.columns([1.2, 1.2, 3])
    if go.button("Show my report", type="primary", disabled=result is None, width="stretch"):
        state.result = result
        del state["table"]  # the raw file, names included, is dropped here
        st.rerun()
    back.button("Use another file", on_click=reset, width="stretch")


# ---------- 3. Report ----------

def pick_period(sales):
    """One filter row that scopes the figures, charts and product list."""
    first, last = sales["date"].min(), sales["date"].max()
    span = (last - first).days + 1
    choices = [n for n in (30, 90) if span > n]
    labels = [f"{n} days" for n in choices] + ["All", "Custom"]
    default = "90 days" if span >= 180 else "All"
    a, b, c = st.columns([2.1, 1.3, 1.3], vertical_alignment="bottom")
    pick = a.segmented_control("Period", labels, default=default, required=True, key="period")
    start, end = first, last
    if pick.endswith("days"):
        start = last - pd.Timedelta(days=int(pick.split()[0]) - 1)
    elif pick == "Custom":
        chosen = b.date_input("From and to", (first.date(), last.date()), min_value=first.date(),
                              max_value=last.date(), format="DD/MM/YYYY")
        if len(chosen) != 2:
            st.info("Choose an end date.")
            st.stop()
        start, end = map(pd.Timestamp, chosen)
    names = sorted(sales["category"].unique())
    category = c.selectbox("Category", ["All categories"] + names) if len(names) > 1 else "All categories"
    return start, end, category


def show_table(frame, money, column_config):
    """Rupee columns get Indian commas and still sort as numbers."""
    styled = frame.style.format({c: inr for c in money if c in frame}, na_rep="")
    st.dataframe(styled, hide_index=True, width="stretch", column_config=column_config)


def report_page():
    result = state.result
    a, b = st.columns([4, 1], vertical_alignment="center")
    a.html(ui.BRAND)
    b.button("Use another file", on_click=reset, width="stretch")

    everything = result.sales
    start, end, category = pick_period(everything)
    sales = everything if category == "All categories" else everything[everything["category"] == category]
    period = f"{day(start)} to {day(end)}"
    st.caption(f"{state.name} · {period}" + ("" if category == "All categories" else f" · {category}"))

    args = dict(start=start, end=end)
    now = analysis.run(sales, "Key numbers", **args).iloc[0]
    products = analysis.run(sales, "Products", **args)
    if products.empty:
        st.info("No sales in this period. Choose a longer period or another category.")
        return
    weekdays = analysis.run(sales, "Weekdays", **args)
    stock = analysis.stock_position(everything)
    stock = stock[stock["product"].isin(sales["product"].unique())]
    has_cost, has_stock = pd.notna(now["margin"]), stock["stock"].notna().any()

    prev = analysis.previous_period(everything, start, end)
    before = analysis.run(sales, "Key numbers", start=prev[0], end=prev[1]).iloc[0] if prev else None

    def change(f):
        if before is None or pd.isna(before[f]) or before[f] <= 0:
            return None
        return now[f] / before[f] - 1

    versus = f"vs previous {(end - start).days + 1} days"

    def kpi(label, f, value, note):
        c = change(f)
        return label, value, c, versus if c is not None else note

    per_day = now["revenue"] / ((end - start).days + 1)
    items = [kpi("Sales", "revenue", inr(now["revenue"]), f"{inr(per_day)} a day")]
    if has_cost:
        covered = now["costed_revenue"] / now["revenue"] if now["revenue"] else 0
        note = "after cost of goods" if covered > 0.995 else f"for the {covered:.0%} of sales with a cost"
        items.append(kpi("Gross profit", "profit", inr(now["profit"]), note))
        items.append(("Profit per ₹100 sold", f"₹{now['margin'] * 100:.1f}", None,
                      f"was ₹{before['margin'] * 100:.1f} before" if before is not None and pd.notna(before["margin"])
                      else "gross margin"))
    if now["bills"]:
        items.append(kpi("Bills", "bills", f"{int(now['bills']):,}", f"{inr(now['revenue'] / now['bills'])} each"))
    else:
        items.append(kpi("Units sold", "units", f"{now['units']:,.0f}", "after returns"))
    if len(items) < 4:
        items.append(("Products sold", f"{len(products):,}", None, "different items"))
    if len(items) < 4:
        items.append(("Selling days", f"{int(now['selling_days'])}", None, "days with a sale"))
    st.html(ui.kpis(items))

    todo = actions.build(now, products, stock, weekdays,
                         period_days=(end - start).days + 1)
    st.subheader("Do this first")
    if todo:
        st.html(ui.actions(todo))
    else:
        st.success("Nothing urgent. No loss-making, stuck or low-stock items were found.")
    if not has_cost or not has_stock:
        need = " and ".join(n for n, ok in (("cost per unit", has_cost), ("stock left", has_stock)) if not ok)
        st.caption(f"Add {need} to your file to get more advice here.")

    st.write("")
    tabs = st.tabs(["Sales", "Products", "Reorder", "Stuck stock", "Share"]
                   + (["Customers"] if everything["customer"].notna().any() else []))
    with tabs[0]:
        sales_tab(sales, start, end, weekdays, has_cost)
    with tabs[1]:
        products_tab(products, has_cost)
    with tabs[2]:
        order = reorder_tab(stock, has_stock, everything["date"].max())
    with tabs[3]:
        slow = slow_tab(stock, has_stock)
    with tabs[4]:
        share_tab(period, items, todo, products, order, slow, now, has_cost, category)
    if len(tabs) > 5:
        with tabs[5]:
            customers_tab(sales, start, end)

    st.write("")
    with st.expander("How these numbers were made"):
        st.write(f"{len(everything):,} of {result.total_rows:,} rows in your file were used.")
        for note in result.notes:
            st.markdown(f"- {note}")
        st.write("Every figure comes from one of these SQL queries, run on your cleaned file.")
        name = st.selectbox("Query", list(analysis.QUERIES))
        st.code(analysis.QUERIES[name].strip(), language="sql")


def chart(fig, key):
    st.plotly_chart(fig, config=charts.CONFIG, width="stretch", key=key, theme=None)


def sales_tab(sales, start, end, weekdays, has_cost):
    grain = analysis.grain_for(start, end)
    trend = analysis.run(sales, "Trend", start=start, end=end, grain=grain)
    a, b = st.columns(2, gap="medium")
    with a.container(border=True, key="card_4"):
        st.markdown(f"**Sales by {grain}**")
        chart(charts.trend(trend, grain, "revenue"), "trend_sales")
    with b.container(border=True, key="card_5"):
        if has_cost:
            st.markdown(f"**Gross profit by {grain}**")
            chart(charts.trend(trend, grain, "profit"), "trend_profit")
        else:
            st.markdown("**Average sales by weekday**")
            chart(charts.weekdays(weekdays, actions.DAYS), "weekday_only")
    if grain != "day":
        st.caption(f"The first and last {grain} can be shorter than a full {grain}.")
    a, b = st.columns(2, gap="medium")
    if has_cost:
        with a.container(border=True, key="card_6"):
            st.markdown("**Average sales by weekday**")
            chart(charts.weekdays(weekdays, actions.DAYS), "weekday")
    cats = analysis.run(sales, "Categories", start=start, end=end).head(8)
    if len(cats) > 1:
        with (b if has_cost else a).container(border=True, key="card_7"):
            st.markdown("**Sales by category**")
            chart(charts.ranked(cats["category"], cats["revenue"], "sales"), "categories")


def products_tab(products, has_cost):
    by = "revenue"
    if has_cost:
        pick = st.segmented_control("Rank by", ["Sales", "Gross profit"], default="Sales", required=True)
        by = "revenue" if pick == "Sales" else "profit"
    ranked = products.dropna(subset=[by]).sort_values(by, ascending=False)
    word = "sales" if by == "revenue" else "gross profit"
    with st.container(border=True, key="card_8"):
        st.markdown(f"**Top {min(10, len(ranked))} products by {word}**")
        chart(charts.ranked(ranked["product"].head(10), ranked[by].head(10), word), "top_products")
    find = st.text_input("Find a product", placeholder="Type part of a name")
    if find:
        ranked = ranked[ranked["product"].str.contains(find, case=False, regex=False)]
    show = ranked[["product", "category", "units", "revenue"] + (["profit", "margin"] if has_cost else [])].copy()
    if has_cost:
        show["margin"] *= 100
    show_table(show, ["revenue", "profit"], {
        "product": st.column_config.TextColumn("Product", width="medium"), "category": "Category",
        "units": st.column_config.NumberColumn("Units", format="%.4g"), "revenue": st.column_config.NumberColumn("Sales"),
        "profit": st.column_config.NumberColumn("Gross profit"),
        "margin": st.column_config.NumberColumn("Margin", format="%.1f%%")})


def reorder_tab(stock, has_stock, today):
    cover = st.slider("Buy enough stock to last (days)", 3, 45, 14)
    order = analysis.reorder_list(stock, cover)
    if has_stock:
        if order.empty:
            st.success(f"Nothing to reorder. Current stock covers the next {cover} days for busy items.")
            return order
        cost = order["order_cost"].sum()
        st.markdown(f"**{len(order)} items to order**" + (f", about **{inr(cost)}** at your cost price" if cost else ""))
        show = order[["product", "stock", "days_left", "units_per_day", "order", "order_cost"]]
    else:
        st.info("Your file has no stock column, so this shows how much you are likely to sell. "
                "Compare it with your shelf.")
        show = order[["product", "units_per_day", "expected"]]
    show_table(show, ["order_cost"], {
        "product": st.column_config.TextColumn("Product", width="medium"),
        "stock": st.column_config.NumberColumn("Stock now", format="%.4g"),
        "days_left": st.column_config.NumberColumn("Days left", format="%.0f"),
        "units_per_day": st.column_config.NumberColumn("Sold per day", format="%.1f"),
        "order": st.column_config.NumberColumn("Order quantity", format="%.0f"),
        "order_cost": st.column_config.NumberColumn("Order cost"),
        "expected": st.column_config.NumberColumn(f"Likely sales, next {cover} days", format="%.0f")})
    st.caption(f"Based on the 30 days up to {day(today)}. It does not know about festivals, offers or expiry "
               "dates, so use a short cover for milk, bread and other fresh items.")
    return order


def slow_tab(stock, has_stock):
    idle = st.slider("Show items with no sale for at least (days)", 15, 120, 45, step=5)
    slow = analysis.slow_list(stock, idle)
    if slow.empty:
        st.success(f"Every item has sold in the last {idle} days.")
        return slow
    value = slow["stock_value"].sum()
    st.markdown(f"**{len(slow)} items are not moving**" + (f", tying up **{inr(value)}**" if value else ""))
    cols = ["product", "last_sold", "days_since_sale"] + (["stock", "stock_value"] if has_stock else [])
    show_table(slow[cols], ["stock_value"], {
        "product": st.column_config.TextColumn("Product", width="medium"),
        "last_sold": st.column_config.DateColumn("Last sold", format="D MMM YYYY"),
        "days_since_sale": st.column_config.NumberColumn("Days since sale", format="%d"),
        "stock": st.column_config.NumberColumn("Stock left", format="%.4g"),
        "stock_value": st.column_config.NumberColumn("Cash tied up")})
    if not has_stock:
        st.caption("Your file has no stock column, so some of these may already be sold out.")
    return slow


def customers_tab(sales, start, end):
    people = analysis.run(sales, "Customers", start=start, end=end)
    if people.empty:
        st.info("No named customers in this period.")
        return
    repeat = people[people["is_repeat"]]
    share = repeat["spent"].sum() / people["spent"].sum() if people["spent"].sum() > 0 else 0
    st.markdown(f"**{len(repeat)} of {len(people)} named customers came back**, and they gave you "
                f"**{share:.0%}** of sales to named customers.")
    show_table(people[["customer", "visits", "spent", "last_visit"]].head(50), ["spent"],
               {"customer": "Customer", "visits": "Days visited", "spent": st.column_config.NumberColumn("Spent"),
                                "last_visit": st.column_config.DateColumn("Last visit", format="D MMM YYYY")})
    st.caption("Names and phone numbers were replaced with codes when your file was read.")


def share_tab(period, items, todo, products, order, slow, now, has_cost, category):
    lines = [(label, value) for label, value, _, _ in items]
    a, b = st.columns(2, gap="medium")
    with a.container(border=True, key="card_9"):
        st.markdown("**Excel report**")
        st.write("Summary, actions, all products, reorder list and stuck stock.")
        names = {"product": "Product", "category": "Category", "units": "Units", "revenue": "Sales",
                 "profit": "Gross profit", "margin": "Margin", "stock": "Stock now", "days_left": "Days left",
                 "order": "Order quantity", "order_cost": "Order cost", "expected": "Likely sales",
                 "last_sold": "Last sold", "days_since_sale": "Days since sale", "stock_value": "Cash tied up"}

        def pick(frame, cols):
            frame = frame[cols].dropna(axis=1, how="all") if len(frame) else frame[cols]
            return frame.rename(columns=names)

        summary = [("Period", period), ("Category", category)] + lines
        sheets = {
            "Summary": pd.DataFrame(summary, columns=["Measure", "Value"]),
            "Do this first": pd.DataFrame([(t.title, t.detail, t.value, t.value_label) for t in todo],
                                          columns=["Action", "Details", "Amount", "Meaning"]),
            "Products": pick(products, ["product", "category", "units", "revenue", "profit", "margin"]),
            "Reorder": pick(order, ["product", "stock", "days_left", "expected", "order", "order_cost"]),
            "Stuck stock": pick(slow, ["product", "last_sold", "days_since_sale", "stock", "stock_value"]),
        }
        formats = {n: report.RUPEE for n in ("Sales", "Gross profit", "Order cost", "Cash tied up")}
        formats |= {"Margin": "0.0%", "Last sold": "d mmm yyyy", "Days left": "0", "Units": "0.##"}
        st.download_button("Download Excel report", report.excel(sheets, formats), "sales_report.xlsx",
                           type="primary", icon=":material/download:")
    with b.container(border=True, key="card_10"):
        st.markdown("**WhatsApp summary**")
        message = report.whatsapp(period, lines, todo)
        st.code(message, language=None, wrap_lines=True)
        st.link_button("Open in WhatsApp", "https://wa.me/?text=" + quote(message), icon=":material/share:")

    with st.container(border=True, key="card_11"):
        st.markdown("**Explain it in my language**")
        key = setting("GEMINI_API_KEY")
        if not key:
            st.caption("The AI explanation is switched off because this app has no Gemini API key. "
                       "Everything else works without it.")
            return
        st.caption("Sends the totals above and product names to Google Gemini. "
                   "Individual sales and customers are never sent.")
        c, d = st.columns([1, 2], vertical_alignment="bottom")
        language = c.selectbox("Language", ai.LANGUAGES)
        facts = {
            "period": period, "category": category, "key_numbers": dict(lines),
            "actions": [{"action": t.title, "details": t.detail, "amount": t.value, "meaning": t.value_label}
                        for t in todo],
            "top_products": [{"product": r.product, "sales": inr(r.revenue),
                              **({"gross_profit": inr(r.profit)} if has_cost and pd.notna(r.profit) else {})}
                             for r in products.head(5).itertuples()],
        }
        used = state.get("ai_used", 0)
        if d.button("Explain my report", disabled=used >= AI_LIMIT):
            state.ai_used = used + 1
            try:
                with st.spinner("Writing the explanation"):
                    state.ai_text = (facts, ai.explain(facts, language, key,
                                                       setting("GEMINI_MODEL", ai.DEFAULT_MODEL)))
            except ai.AIProblem as problem:
                state.pop("ai_text", None)
                st.error(str(problem))
        if used >= AI_LIMIT:
            st.caption(f"You have used all {AI_LIMIT} explanations for this visit.")
        if "ai_text" in state and state.ai_text[0] == facts:
            text = state.ai_text[1]
            st.text(text)
            wrong = ai.unsupported_numbers(text, facts)
            if wrong:
                st.warning("Do not rely on these numbers, which are not in your report: " + ", ".join(wrong))
            else:
                st.caption("Checked: every number in this text appears in your report.")


if "result" in state:
    report_page()
elif "table" in state:
    match_page()
else:
    start_page()
