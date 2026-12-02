
import os
import re
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

OTCHARTS_URL = "https://otcharts.com/v1/candles"


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    return response


@app.route("/")
def home():
    return jsonify({
        "status": "online",
        "message": "Pocket Trading AI API is running"
    })


@app.route("/api/candles", methods=["GET"])
def get_candles():
    api_key = os.environ.get("OTC_API_KEY")

    if not api_key:
        return jsonify({"error": "OTC_API_KEY is not configured"}), 500

    symbol = request.args.get("symbol", "EURUSD_otc")
    limit = request.args.get("limit", "100")

    # السماح بأزواج OTC فقط
    if not re.fullmatch(r"[A-Za-z0-9#]+_otc", symbol):
        return jsonify({"error": "Invalid OTC symbol"}), 400

    try:
        limit = int(limit)
    except ValueError:
        return jsonify({"error": "Invalid limit"}), 400

    limit = max(30, min(limit, 300))

    headers = {
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "PocketTradingAI/1.0"
    }

    params = {
        "venue": "otc",
        "symbol": symbol,
        "tf": 60,
        "limit": limit
    }

    try:
        response = requests.get(
            OTCHARTS_URL,
            headers=headers,
            params=params,
            timeout=20
        )

        try:
            data = response.json()
        except ValueError:
            return jsonify({
                "error": "OTCharts returned an invalid response"
            }), 502

        if response.status_code != 200:
            return jsonify({
                "error": "OTCharts request failed",
                "details": data
            }), response.status_code

        return jsonify(data)

    except requests.RequestException:
        return jsonify({
            "error": "Could not connect to OTCharts"
        }), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
