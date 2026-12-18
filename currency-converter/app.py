from flask import Flask, jsonify, render_template, request
from converter import CurrencyConverter

app = Flask(__name__)
converter = CurrencyConverter("USD")


@app.route("/")
def index():
    return render_template(
        "index.html",
        base_currency=converter.base_currency,
        is_live=converter.is_live,
        currencies=converter.get_supported_currencies(),
        popular_rates=converter.get_popular_rates(),
        history=converter.history,
        summary=converter.get_summary(),
    )


@app.route("/api/convert", methods=["POST"])
def api_convert():
    payload = request.get_json(silent=True) or {}

    try:
        raw_amount = payload.get("amount")
        if raw_amount is None or isinstance(raw_amount, bool):
            raise ValueError("Please provide a valid numeric amount.")
        amount = float(raw_amount)

        from_currency = str(payload.get("from_currency", "")).strip().upper()
        to_currency = str(payload.get("to_currency", "")).strip().upper()

        if not from_currency or not to_currency:
            raise ValueError("Both source and target currencies are required.")

        result = converter.convert(amount, from_currency, to_currency)
        unit_rate = round(
            converter.rates[to_currency] / converter.rates[from_currency], 6
        )

        return jsonify({
            "ok": True,
            "amount": amount,
            "from_currency": from_currency,
            "to_currency": to_currency,
            "result": result,
            "unit_rate": unit_rate,
            "is_live": converter.is_live,
            "history": converter.history,
            "summary": converter.get_summary(),
        })
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    except Exception:
        return jsonify({"ok": False, "error": "Unexpected conversion error."}), 500


@app.route("/api/state", methods=["GET"])
def api_state():
    return jsonify({
        "ok": True,
        "base_currency": converter.base_currency,
        "is_live": converter.is_live,
        "popular_rates": converter.get_popular_rates(),
        "history": converter.history,
        "summary": converter.get_summary(),
    })


@app.route("/api/history/clear", methods=["POST"])
def api_clear_history():
    converter.clear_history()
    return jsonify({
        "ok": True,
        "history": converter.history,
        "summary": converter.get_summary(),
    })


if __name__ == "__main__":
    app.run(debug=True)
