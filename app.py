from flask import Flask, render_template, request, jsonify
import urllib.request
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
# Get your free API key from https://www.exchangerate-api.com
# Then set it as an environment variable: EXCHANGE_API_KEY=your_key_here

API_KEY = os.environ.get("EXCHANGE_API_KEY", "")
BASE_URL = "https://v6.exchangerate-api.com/v6"

# Common currencies with names and flags
CURRENCIES = {
    "USD": ("US Dollar", "🇺🇸"),
    "EUR": ("Euro", "🇪🇺"),
    "GBP": ("British Pound", "🇬🇧"),
    "INR": ("Indian Rupee", "🇮🇳"),
    "JPY": ("Japanese Yen", "🇯🇵"),
    "AUD": ("Australian Dollar", "🇦🇺"),
    "CAD": ("Canadian Dollar", "🇨🇦"),
    "CHF": ("Swiss Franc", "🇨🇭"),
    "CNY": ("Chinese Yuan", "🇨🇳"),
    "SGD": ("Singapore Dollar", "🇸🇬"),
    "AED": ("UAE Dirham", "🇦🇪"),
    "MYR": ("Malaysian Ringgit", "🇲🇾"),
    "THB": ("Thai Baht", "🇹🇭"),
    "KRW": ("South Korean Won", "🇰🇷"),
    "HKD": ("Hong Kong Dollar", "🇭🇰"),
    "SEK": ("Swedish Krona", "🇸🇪"),
    "NOK": ("Norwegian Krone", "🇳🇴"),
    "NZD": ("New Zealand Dollar", "🇳🇿"),
    "MXN": ("Mexican Peso", "🇲🇽"),
    "BRL": ("Brazilian Real", "🇧🇷"),
    "ZAR": ("South African Rand", "🇿🇦"),
    "RUB": ("Russian Ruble", "🇷🇺"),
    "TRY": ("Turkish Lira", "🇹🇷"),
    "SAR": ("Saudi Riyal", "🇸🇦"),
    "PKR": ("Pakistani Rupee", "🇵🇰"),
}

@app.route("/")
def index():
    return render_template("index.html", currencies=CURRENCIES)

@app.route("/convert")
def convert():
    try:
        amount   = float(request.args.get("amount", 1))
        from_cur = request.args.get("from", "USD").upper()
        to_cur   = request.args.get("to", "INR").upper()

        if amount <= 0:
            return jsonify({"error": "Amount must be greater than 0"}), 400
        if from_cur not in CURRENCIES or to_cur not in CURRENCIES:
            return jsonify({"error": "Invalid currency code"}), 400

        url = f"{BASE_URL}/{API_KEY}/pair/{from_cur}/{to_cur}/{amount}"
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read())

        if data.get("result") != "success":
            return jsonify({"error": "API error: " + data.get("error-type", "unknown")}), 500

        rate         = data["conversion_rate"]
        result       = data["conversion_result"]
        last_updated = data.get("time_last_update_utc", "")[:16]

        return jsonify({
            "amount":       amount,
            "from":         from_cur,
            "to":           to_cur,
            "rate":         rate,
            "result":       result,
            "last_updated": last_updated,
            "from_name":    CURRENCIES[from_cur][0],
            "to_name":      CURRENCIES[to_cur][0],
            "from_flag":    CURRENCIES[from_cur][1],
            "to_flag":      CURRENCIES[to_cur][1],
        })

    except urllib.error.HTTPError as e:
        if e.code == 403:
            return jsonify({"error": "Invalid API key. Check your EXCHANGE_API_KEY."}), 403
        return jsonify({"error": f"HTTP error {e.code}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/rates")
def rates():
    """Return all rates for a base currency (for the rates table)."""
    try:
        base = request.args.get("base", "USD").upper()
        url  = f"{BASE_URL}/{API_KEY}/latest/{base}"
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read())

        if data.get("result") != "success":
            return jsonify({"error": data.get("error-type", "unknown")}), 500

        # Filter to only our supported currencies
        all_rates = data["conversion_rates"]
        filtered  = {
            code: {
                "rate": all_rates[code],
                "name": CURRENCIES[code][0],
                "flag": CURRENCIES[code][1],
            }
            for code in CURRENCIES if code in all_rates
        }
        return jsonify({"base": base, "rates": filtered,
                        "last_updated": data.get("time_last_update_utc", "")[:16]})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
