"""Disegna la media annuale delle massime giornaliere e la sua regressione."""

from pathlib import Path
import sqlite3
from statistics import linear_regression

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DATABASE = Path(__file__).with_name("meteodata.db")


def main() -> None:
    if not DATABASE.is_file():
        raise SystemExit(f"Database non trovato: {DATABASE}")

    try:
        with sqlite3.connect(DATABASE) as connessione:
            risultati = connessione.execute("""
                SELECT CAST(substr(time, 1, 4) AS INTEGER) AS anno,
                       AVG(temperature_2m_max)
                FROM meteodata
                GROUP BY anno
                ORDER BY anno
            """).fetchall()
    except sqlite3.Error as errore:
        raise SystemExit(f"Impossibile leggere il database: {errore}") from errore

    if len(risultati) < 2 or any(media is None for _, media in risultati):
        raise SystemExit("Servono almeno due anni con dati delle temperature massime")

    anni, medie_massime = zip(*risultati)
    regressione = linear_regression(anni, medie_massime)
    valori_regressione = [
        regressione.intercept + regressione.slope * anno for anno in anni
    ]
    fig, ax = plt.subplots(figsize=(17, 6))
    ax.plot(
        anni, medie_massime, color="#c0392b", marker="o", markersize=4,
        linewidth=1.8, label="Media annuale delle massime giornaliere",
    )
    ax.plot(
        anni, valori_regressione, color="#2674a6", linestyle="--",
        linewidth=2.2,
        label=f"Regressione lineare ({regressione.slope * 10:+.2f} °C/decennio)",
    )
    ax.set_xticks(anni)
    ax.tick_params(axis="x", labelrotation=90, labelsize=7)
    ax.set_xlabel("Anno")
    ax.set_ylabel("Media annuale di temperature_2m_max (°C)")
    ax.set_title("Media annuale delle temperature massime giornaliere")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="upper left")
    fig.tight_layout()

    destinazione = Path(__file__).with_name(
        f"grafico_media_massime_annuali_{anni[0]}_{anni[-1]}.png"
    )
    fig.savefig(destinazione, dpi=160)
    plt.close(fig)
    print(f"Grafico salvato in {destinazione}")


if __name__ == "__main__":
    main()
