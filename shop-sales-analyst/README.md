# Shop Sales Analyst

Upload a shop's sales file and see what earns, what loses money, what to reorder and what is stuck.

Built for small shop owners who have billing exports but no analyst. Works on a phone.

## What it does

- Reads Excel and CSV exports, including title rows, total rows, returns, `₹1,25,000` amounts and day-first dates
- Lists up to four actions, each with a rupee amount: below-cost items, low stock, stuck stock, thin margins, best day
- Shows sales, gross profit, products, reorder quantities and repeat customers for any period
- Exports an Excel report and a WhatsApp summary
- Optionally explains the report in English, Hindi, Marathi or Konkani with Gemini, then flags any number that is not in the report

## How it works

| Step | File | Tools |
|---|---|---|
| Read and clean | `shop/ingest.py` | pandas |
| Calculate | `shop/analysis.py` | SQL on DuckDB (CTEs, window functions) |
| Advise | `shop/actions.py` | Plain rules, no AI |
| Explain (optional) | `shop/ai.py` | Gemini API and a number check |
| Show | `app.py`, `shop/charts.py`, `shop/ui.py` | Streamlit, Plotly |

## Run it

Needs Python 3.12 or newer.

```bash
pip install -r requirements-dev.txt
```

```bash
streamlit run app.py
```

```bash
python -m pytest
```

## Deploy on Streamlit Community Cloud

1. Put this folder's contents at the top level of its own GitHub repository. Streamlit reads `.streamlit/config.toml` (theme, upload limit) from the top level.
2. At share.streamlit.io, create an app from that repository with `app.py` as the main file.
3. Optional AI: in the app's settings, under Secrets, add `GEMINI_API_KEY = "your key"`. Set `GEMINI_MODEL` to change the model. Never commit the key.

## Privacy

- Uploads stay in server memory for the visit. The app does not write them to disk or a database.
- Customer names and phone numbers are replaced with codes while the file is read.
- Gemini is called only when the user clicks the button. It receives totals and product names, never sales rows or customers.

## Limits

- Reorder quantities use the average of the last 30 days. They do not allow for festivals, offers or expiry dates.
- Gross profit is sales minus cost of goods. Rent, salaries and tax are not included.
- There are no accounts and no saved history. Files are limited to 25 MB and 300,000 rows.
- The AI check confirms that numbers appear in the report, not that each sentence is right.

`sample/sample_sales.csv` is invented data made by `sample/make_sample.py`.
