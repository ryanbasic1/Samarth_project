# Project Samarth

An intelligent Q&A chatbot built with Flask, HTML, CSS, and JavaScript that answers questions about district-wise rainfall in 2019 using a real CSV dataset.

## Folder Structure

```
Project Samarth/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── rainfall_2019_district.csv
├── services/
│   ├── __init__.py
│   ├── data_loader.py
│   └── qa_engine.py
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
└── tests/
    └── test_app.py
```

## Setup (Windows PowerShell)

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies

```powershell
pip install -r requirements.txt
```

3. Run the app

```powershell
python app.py
```

Then open http://127.0.0.1:5000/ in your browser.

## What you can ask

- "What is the average rainfall in Tamil Nadu?"
- "Which district had the highest rainfall?"
- "Lowest 5 districts by rainfall"
- "Rainfall in Chennai"

If you ask for "Top/Lowest N" districts, the app will also render a small bar chart.

## Tech Notes

- Backend: Flask + pandas
- Frontend: vanilla JS + Chart.js (CDN)
- No external AI models — just keyword parsing and data analysis

## Tests

Run basic tests with:

```powershell
python -m unittest -v
```

## Data Source

IMD 2019 district rainfall (curated for Tamil Nadu). Displayed in-app as:
"Source: rainfall_2019_district.csv (IMD Data - data.gov.in)."

"summary " :- To run the project u have to just import the source code through github and then install the two dependencies 1)flask 2) pandas using the command - pip install pandas , flask
then navigate to the project folder and run the command - " python app.py"
