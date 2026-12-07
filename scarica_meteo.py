"""Scarica i dati giornalieri di un anno da Open-Meteo."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


URL_BASE = "https://archive-api.open-meteo.com/v1/archive"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anno", type=int, help="anno da scaricare, per esempio 2025")
    args = parser.parse_args()
    if not 1 <= args.anno <= 9999:
        parser.error("anno deve essere compreso tra 1 e 9999")

    parametri = {
        "latitude": 45.4386,
        "longitude": 10.9928,
        "start_date": f"{args.anno:04d}-01-01",
        "end_date": f"{args.anno:04d}-12-31",
        "daily": "temperature_2m_max,temperature_2m_min,temperature_2m_mean,precipitation_sum",
        "timezone": "Europe/Rome",
    }
    url = f"{URL_BASE}?{urlencode(parametri)}"
    destinazione = Path(__file__).with_name(f"meteo_{args.anno}.txt")

    try:
        with urlopen(url, timeout=30) as risposta:
            dati = json.load(risposta)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as errore:
        raise SystemExit(f"Download non riuscito: {errore}") from errore

    destinazione.write_text(
        json.dumps(dati, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Dati salvati in {destinazione}")


if __name__ == "__main__":
    main()
