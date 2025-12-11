# Streamlit Data Dashboard Builder

## Overview

This is a dynamic data dashboard web application built using Python, Streamlit, and Plotly. The application allows users to upload CSV or Excel datasets, apply filters, and generate interactive charts without writing any code. It is designed to provide a lightweight, browser-based alternative to traditional analytics tools like Power BI or Excel.

## Features

* Upload CSV or Excel files, or use built-in sample datasets (`Iris`, `Tips`).
* Automatic parsing of date columns.
* Display dataset overview: rows, columns, memory usage, and raw data table.
* Filter datasets:

  * Numeric filters with sliders.
  * Categorical filters with multi-select.
  * Date range filters.
* Dynamic chart builder supporting:

  * Line, Bar, Area, Scatter, Pie, Histogram.
  * Grouping and aggregation (sum, mean, median, count, min, max).
  * Custom chart title and height.
  * Color and size customization.
* Dashboard layout:

  * Multi-chart grid layout.
  * Move-up and delete charts.
* Export filtered data as CSV or Excel.
* Fully interactive and responsive UI.

## Tech Stack

* **Python 3.x**
* **Streamlit** for UI and web app framework.
* **Plotly Express** for interactive charts.
* **Pandas** for data manipulation.
* **OpenPyXL** for Excel export support.

## Installation

1. Clone the repository:

   ```bash
   git clone <repository_url>
   cd <repository_folder>
   ```

2. Create a virtual environment and activate it:

   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

3. Install required packages:

   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Run the Streamlit app with:

```bash
streamlit run streamlit_dashboard_fixed.py
```

Open the URL provided by Streamlit in your browser (usually `http://localhost:8501`).

## Usage

1. Upload a CSV or Excel file, or select a sample dataset.
2. Optionally enable automatic date parsing.
3. View the dataset overview and optionally the raw data table.
4. Apply filters on numeric, categorical, or date columns.
5. Build charts using the Chart Builder sidebar:

   * Select chart type, X/Y axes, color, size, group, aggregation.
   * Add chart to the dashboard.
6. Reorder charts using move-up buttons.
7. Delete charts if needed.
8. Download filtered data as CSV or Excel.

## Code Structure

* `load_file()` – Loads CSV/Excel and handles errors.
* `safe_parse_dates()` – Attempts to convert object columns to datetime.
* `make_chart()` – Generates Plotly charts based on user configuration.
* `st.session_state` – Maintains charts, filtered data, and UI state.
* Main Streamlit layout handles sidebar controls, filters, chart rendering, and export functionality.

## Key Concepts

* **Session State:** Keeps track of charts and filters across reruns.
* **Dynamic Charting:** Single function (`make_chart`) handles all chart types.
* **Filters:** Applied to a copy of the dataset for safe and interactive exploration.
* **Rerun:** `st.rerun()` refreshes the dashboard after moving or deleting charts.

## Improvements / Future Work

* Drag-and-drop chart reordering.
* Custom color themes and templates.
* PDF export of dashboards.
* User authentication and multi-user support.
* Integration with cloud storage or live datasets.

## Author

* **Your Name**
* Project developed for learning, interviews, and demonstration purposes.

## License

* MIT License
