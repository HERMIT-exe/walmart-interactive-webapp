# Walmart Sales Intelligence Dashboard — Streamlit App

An interactive web dashboard built with Streamlit and Plotly, analysing 45,000+ weekly Walmart sales records across 45 stores.

## Features
- **5 KPI cards** — Total Revenue, Avg Weekly Sales, Holiday Uplift %, Top Store, Stores Analysed
- **Sidebar filters** — filter by Year, Store Type (A/B/C), and individual Stores in real time
- **7 interactive charts** — all hoverable, zoomable, and filterable
  - Monthly sales trend (area line)
  - Holiday vs regular week comparison (bar)
  - Top 15 stores by revenue (horizontal bar)
  - Revenue share by store type (donut)
  - Store-vs-store performance over time (multi-line)
  - Correlation heatmap (all external factors)
  - Scatter plot with trendline — any external factor vs sales
- **Quarterly revenue trend** — year-over-year grouped bar chart

## Quick Start
```bash
pip install -r requirements.txt
streamlit run app.py
```
Then open http://localhost:8501 in your browser.

## Tech Stack
Python · Streamlit · Plotly · Pandas · NumPy
