# PortfolioIQ — Monte Carlo Stock Simulator (Bloomberg-style terminal)

Python backend (Flask + yfinance) → Yahoo Finance search / prices / dividends.
Frontend (static/index.html) → terminal UI; simulation engine runs in a browser Web Worker.

    python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python server.py                                       # open http://localhost:5000
