"""Confronta le temperature medie mensili di tre anni nel database SQLite."""

import argparse
from pathlib import Path
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DATABASE = Path(__file__).with_name("meteodata.db")
MESI = ("Gen", "Feb", "Mar", "Apr", "Mag", "Giu", "Lug", "Ago", "Set", "Ott", "Nov", "Dic")
COLORI = ("#c0392b", "#2980b9", "#2e8b57")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anni", nargs=3, type=int, help="tre anni da confrontare")
    args = parser.parse_args()
    if any(not 1 <= anno <= 9999 for anno in args.anni) or len(set(args.anni)) != 3:
        parser.error("indicare tre anni distinti tra 1 e 9999")
    if not DATABASE.is_file():
        parser.error(f"database non trovato: {DATABASE}")

    try:
        with sqlite3.connect(DATABASE) as connessione:
            risultati = connessione.execute("""
                SELECT substr(time, 1, 4) AS anno,
                       CAST(substr(time, 6, 2) AS INTEGER) AS mese,
                       AVG(temperature_2m_mean)
                FROM meteodata
                WHERE substr(time, 1, 4) IN (?, ?, ?)
                GROUP BY anno, mese
                ORDER BY anno, mese
            """, tuple(f"{anno:04d}" for anno in args.anni)).fetchall()
    except sqlite3.Error as errore:
        parser.error(f"impossibile leggere il database: {errore}")

    medie = {(int(anno), mese): valore for anno, mese, valore in risultati}
    mancanti = [
        f"{anno}-{mese:02d}"
        for anno in args.anni
        for mese in range(1, 13)
        if (anno, mese) not in medie or medie[anno, mese] is None
    ]
    if mancanti:
        parser.error("dati mensili mancanti: " + ", ".join(mancanti))

    mesi = list(range(1, 13))
    fig, ax = plt.subplots(figsize=(11, 6))
    for anno, colore in zip(args.anni, COLORI):
        ax.plot(
            mesi,
            [medie[anno, mese] for mese in mesi],
            marker="o",
            linewidth=2,
            label=str(anno),
            color=colore,
        )

    ax.set_xticks(mesi, MESI)
    ax.set_xlabel("Mese")
    ax.set_ylabel("Temperatura media mensile (°C)")
    ax.set_title("Temperatura media mensile: " + ", ".join(map(str, args.anni)))
    ax.grid(axis="y", alpha=0.3)
    ax.legend(title="Anno")
    fig.tight_layout()

    destinazione = Path(__file__).with_name(
        "confronto_meteo_" + "_".join(map(str, args.anni)) + ".png"
    )
    fig.savefig(destinazione, dpi=160)
    plt.close(fig)
    print(f"Grafico salvato in {destinazione}")


if __name__ == "__main__":
    main()
