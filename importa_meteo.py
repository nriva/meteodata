"""Importa un file JSON di Open-Meteo nella tabella SQLite meteodata."""

import argparse
from datetime import date
import json
import math
from pathlib import Path
import sqlite3


CAMPI_NUMERICI = (
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
)
DATABASE = Path(__file__).with_name("meteodata.db")


def leggi_righe(percorso: Path) -> list[tuple]:
    with percorso.open(encoding="utf-8") as file:
        daily = json.load(file)["daily"]

    colonne = ("time", *CAMPI_NUMERICI)
    lunghezza = len(daily["time"])
    if any(len(daily[campo]) != lunghezza for campo in colonne):
        raise ValueError("le serie giornaliere hanno lunghezze diverse")

    righe = []
    for valori in zip(*(daily[campo] for campo in colonne)):
        giorno, *misure = valori
        if not isinstance(giorno, str) or date.fromisoformat(giorno).isoformat() != giorno:
            raise ValueError(f"data non valida: {giorno!r}")
        for campo, valore in zip(CAMPI_NUMERICI, misure):
            if valore is not None and (
                isinstance(valore, bool)
                or not isinstance(valore, (int, float))
                or not math.isfinite(valore)
            ):
                raise ValueError(f"valore non numerico per {campo} del {giorno}: {valore!r}")
        righe.append(valori)
    return righe


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="file scaricato, per esempio meteo_2025.txt")
    args = parser.parse_args()
    percorso = args.file
    if not percorso.is_absolute() and not percorso.exists():
        percorso = Path(__file__).parent / percorso

    try:
        righe = leggi_righe(percorso)
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as errore:
        parser.error(f"impossibile leggere {percorso}: {errore}")

    with sqlite3.connect(DATABASE) as connessione:
        connessione.execute("""
            CREATE TABLE IF NOT EXISTS meteodata (
                time TEXT PRIMARY KEY,
                temperature_2m_max REAL,
                temperature_2m_min REAL,
                temperature_2m_mean REAL,
                precipitation_sum REAL
            )
        """)
        connessione.executemany("""
            INSERT INTO meteodata (
                time, temperature_2m_max, temperature_2m_min,
                temperature_2m_mean, precipitation_sum
            ) VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(time) DO UPDATE SET
                temperature_2m_max = excluded.temperature_2m_max,
                temperature_2m_min = excluded.temperature_2m_min,
                temperature_2m_mean = excluded.temperature_2m_mean,
                precipitation_sum = excluded.precipitation_sum
        """, righe)

    print(f"Importate {len(righe)} righe da {percorso} in {DATABASE}")


if __name__ == "__main__":
    main()
