"""PortfolioIQ backend: Flask + yfinance. Serves the terminal UI and Yahoo Finance data."""
import datetime as dt
from flask import Flask, jsonify, request, send_from_directory
import yfinance as yf

app = Flask(__name__, static_folder="static", static_url_path="/static")
TAPE = ["^GSPC", "^IXIC", "^DJI", "^VIX", "^TNX", "GC=F", "CL=F", "EURUSD=X", "BTC-USD"]
TAPE_NAMES = {"^GSPC": "S&P 500", "^IXIC": "NASDAQ", "^DJI": "DOW", "^VIX": "VIX", "^TNX": "US 10Y",
              "GC=F": "GOLD", "CL=F": "WTI", "EURUSD=X": "EUR/USD", "BTC-USD": "BTC"}


def closes(symbols, **kw):
    """Return a DataFrame of Close prices with one column per symbol (works across yfinance versions)."""
    df = yf.download(list(symbols), progress=False, auto_adjust=True, **kw)
    c = df["Close"]
    if getattr(c, "ndim", 2) == 1:
        c = c.to_frame(symbols[0])
    return c


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])
    try:
        quotes = yf.Search(q, max_results=10).quotes
        out = [{"symbol": x["symbol"], "name": x.get("shortname") or x.get("longname") or "",
                "exch": x.get("exchDisp", "")}
               for x in quotes if x.get("quoteType") in ("EQUITY", "ETF", "INDEX", "MUTUALFUND")]
    except Exception:
        out = []
    return jsonify(out)


@app.route("/api/history")
def history():
    syms = [s for s in request.args.get("symbols", "").split(",") if s]
    years = min(30, int(float(request.args.get("years", 10))))
    try:
        c = closes(syms, period="%dy" % years)
        missing = [s for s in syms if s not in c.columns]
        if missing:
            return jsonify({"error": "No Yahoo Finance data for: " + ", ".join(missing)}), 404
        c = c[syms].dropna()  # common trading days only
        div = {}
        for s in syms:
            try:
                d = yf.Ticker(s).dividends
                d = d[d.index >= d.index.max() - dt.timedelta(days=365)]
                div[s] = float(d.sum() / c[s].iloc[-1])
            except Exception:
                div[s] = 0.0
        return jsonify({"dates": [d.strftime("%Y-%m-%d") for d in c.index],
                        "prices": {s: [float(x) for x in c[s].values] for s in syms},
                        "divYield": div})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tape")
def tape():
    try:
        c = closes(TAPE, period="5d")
        out = []
        for s in TAPE:
            if s in c.columns:
                x = c[s].dropna()
                if len(x) >= 2:
                    out.append({"symbol": TAPE_NAMES[s], "last": float(x.iloc[-1]),
                                "chg": float(x.iloc[-1] / x.iloc[-2] - 1)})
        return jsonify(out)
    except Exception:
        return jsonify([])


if __name__ == "__main__":
    print("PortfolioIQ → http://localhost:5000")
    app.run(host="127.0.0.1", port=5000)
