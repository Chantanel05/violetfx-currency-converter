import json
import urllib.request


class CurrencyConverter:
    def __init__(self, base_currency="USD"):
        self.base_currency = base_currency.upper()
        self.fallback_usd_rates = {
            "USD": 1.0,
            "PHP": 58.0,
            "EUR": 0.92,
            "JPY": 150.0,
            "GBP": 0.79,
        }
        self.history = []
        self.rates = {}
        self.is_live = False
        self.fetch_rates()

    def fetch_rates(self):
        self.rates = {}
        domain = "open." + "er-api.com"
        url = f"https://{domain}/v6/latest/{self.base_currency}"

        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                raw_text = response.read().decode("utf-8")
                data = json.loads(raw_text)
                if data.get("result") != "success" or "rates" not in data:
                    raise ValueError("Unexpected API response format.")
                self.rates = data["rates"]
                self.is_live = True
        except Exception:
            self.is_live = False
            if self.base_currency not in self.fallback_usd_rates:
                raise ValueError(
                    f"Unsupported base currency for offline mode: {self.base_currency}"
                )
            base_rate = self.fallback_usd_rates[self.base_currency]
            for currency, rate in self.fallback_usd_rates.items():
                self.rates[currency] = rate / base_rate

    def convert(self, amount, from_currency, to_currency):
        if amount <= 0:
            raise ValueError("Amount must be greater than 0.")

        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        if from_currency not in self.rates or to_currency not in self.rates:
            raise ValueError("Unsupported currency code.")

        result = (amount / self.rates[from_currency]) * self.rates[to_currency]
        rounded_result = round(result, 2)

        self.history.append({
            "amount": amount,
            "from": from_currency,
            "to": to_currency,
            "result": rounded_result,
            "is_live": self.is_live,
        })

        return rounded_result

    def get_summary(self):
        from_counts = {}
        to_counts = {}

        for entry in self.history:
            from_curr = entry["from"]
            to_curr = entry["to"]
            from_counts[from_curr] = from_counts.get(from_curr, 0) + 1
            to_counts[to_curr] = to_counts.get(to_curr, 0) + 1

        return {
            "total_conversions": len(self.history),
            "from_counts": from_counts,
            "to_counts": to_counts,
        }

    def clear_history(self):
        self.history = []

    def get_supported_currencies(self):
        return sorted(self.rates.keys())

    def get_popular_rates(self, targets=None):
        if targets is None:
            targets = ["USD", "PHP", "EUR", "JPY", "GBP"]

        popular = {}
        for code in targets:
            code = code.upper()
            if code in self.rates:
                popular[code] = round(self.rates[code], 4)

        return popular
