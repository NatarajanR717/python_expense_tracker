# Smart Expense Analyzer

A modular Python & Data Science web application to track daily expenses, store them in SQLite, analyze spending trends with Pandas, and visualize insights with Matplotlib and Streamlit.

## Features

- Add, edit, and delete daily expenses
- Categorize expenses (`Food`, `Travel`, `Shopping`, `Bills`, `Health`, `Education`, `Others`)
- Persistent local storage with SQLite (`data/expenses.db`)
- Total, monthly, and category-wise spending summaries
- Daily and monthly spending trend charts (Bar, Pie, Line)
- Interactive category & month filters
- Export filtered expense reports as CSV

## Tech Stack

- **Python 3**
- **SQLite (`sqlite3`)** — Local relational database
- **Pandas & NumPy** — Data cleaning, filtering, grouping, and aggregation
- **Matplotlib** — Data visualization
- **Streamlit** — Interactive web dashboard
- **Pytest** — Automated unit testing

## Project Structure

```text
smart_expense_analyzer/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
├── src/
│   ├── models/expense.py
│   ├── database/db_manager.py
│   ├── services/expense_service.py
│   ├── analysis/analyzer.py
│   ├── analysis/visualizer.py
│   └── utils/
│       ├── constants.py
│       └── helpers.py
└── tests/
    ├── test_expense.py
    ├── test_db_manager.py
    └── test_analyzer.py
```

## Setup & Run

```powershell
# 1. Create and activate virtual environment
py -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the Streamlit app
streamlit run app.py

# 4. Run unit tests
pytest -v
```
