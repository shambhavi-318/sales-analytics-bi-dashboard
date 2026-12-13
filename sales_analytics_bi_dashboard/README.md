# End-to-End Business Sales Analytics & BI Dashboard

A beginner-friendly portfolio project built with **Python, Pandas, SQLite, Streamlit and Plotly**.

## Features
- Loads a sales CSV and validates required columns.
- Cleans column names, dates, numeric fields, missing values and duplicate order IDs.
- Stores cleaned data in a local SQLite database.
- Interactive filters for date, region, product category and sales channel.
- KPI cards: revenue, profit, orders, customers and profit margin.
- Monthly revenue/profit trend, regional revenue, category share and top products.
- Summary table, transaction-level view and filtered CSV download.
- Basic data quality report.

> The included dataset is synthetic sample data created for learning and portfolio demonstration. Do not describe it as real company data.

## 1. Requirements
- Python 3.10 or newer
- VS Code (recommended)
- Internet connection for installing Python packages

Check Python:
```bash
python --version
```

## 2. Open the project
Extract the ZIP. In VS Code, open the folder `sales_analytics_bi_dashboard`.

## 3. Create a virtual environment

Windows PowerShell:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Alternative Command Prompt:
```cmd
venv\Scripts\activate
```

## 4. Install dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Run the dashboard
```bash
streamlit run app.py
```
Streamlit will open the dashboard in your browser. If it does not, open the local URL printed in the terminal (usually `http://localhost:8501`).

## 6. Use your own CSV
Use the sidebar uploader. Your CSV must contain these columns:
```text
order_id, order_date, customer_id, product, category, region,
sales_channel, quantity, unit_price, discount_pct, revenue, cost, profit
```
Dates should be parseable by Pandas. Numeric columns should contain numeric values. The app recalculates `profit = revenue - cost`.

## 7. How the pipeline works
1. **Extract:** read the default CSV or uploaded CSV.
2. **Transform:** standardize column names, parse dates, convert numeric fields, remove unusable rows and duplicate order IDs.
3. **Load:** write the cleaned table to `sales_analytics.db` using SQLite.
4. **Analyse:** calculate KPIs and group sales by month, region, category and product.
5. **Visualize:** display interactive charts and tables using Streamlit and Plotly.

## 8. Suggested GitHub repository description
Interactive sales analytics dashboard with a Pandas ETL pipeline, SQLite storage, business KPIs, and Plotly visualizations built using Streamlit.

Suggested topics: `python`, `pandas`, `sqlite`, `streamlit`, `plotly`, `data-analytics`, `business-intelligence`, `etl`.

## 9. Resume bullet (use after you have run and tested it)
**Business Sales Analytics & BI Dashboard | Python, Pandas, SQLite, Streamlit, Plotly**
- Built an end-to-end sales analytics dashboard with a CSV-to-SQLite ETL pipeline, data cleaning and interactive business reporting.
- Developed KPI metrics for revenue, profit, order volume, customer count and profit margin, with filters for date, region, category and sales channel.
- Visualized monthly performance, regional revenue, category contribution and top-selling products; enabled filtered transaction exports.

Only include this project on your resume after you have successfully run it and can explain the code.

## 10. Files
- `app.py` — complete Streamlit application and ETL logic.
- `data/sales_data.csv` — synthetic sample sales data.
- `requirements.txt` — Python dependencies.
- `sales_analytics.db` — generated automatically the first time the app runs.
