# Group 13 — Abuja & Lagos House Price Monitor (SEN 381)

Interactive Plotly Dash dashboard exploring 11,254 cleaned residential property sales
in Abuja and Lagos (derived from Nigeria Property Centre listings via Kaggle).

## Active Group Members
- Miyetti Zoe Lawal (`VUG/SEN/24/13082`)
- Mahmud Kamaldeen (`VUG/SEN/24/11395`)
- AMU Yuadoo Douglas (`VUG/SEN/24/11220`)

## Run Locally
```bash
python -m venv .venv
.venv\Scripts\activate      # Windows (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python app.py               # Open http://127.0.0.1:8050
```

## Deploy on Render
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:server`
- Blueprint config included in `render.yaml`.
