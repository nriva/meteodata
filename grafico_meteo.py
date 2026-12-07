"""Crea un grafico delle temperature medie mensili tra due anni inclusi."""

import argparse
from pathlib import Path
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DATABASE = Path(__file__).with_name("meteodata.db")
MESI = ("Gen", "Feb", "Mar", "Apr", "Mag", "Giu", "Lug", "Ago", "Set", "Ott", "Nov", "Dic")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anno_inizio", type=int, help="primo anno, per esempio 1970")
    parser.add_argument("anno_fine", type=int, help="ultimo anno, per esempio 1979")
    args = parser.parse_args()
    if not 1 <= args.anno_inizio <= args.anno_fine <= 9999:
        parser.error("gli anni devono essere tra 1 e 9999, in ordine crescente")
    if not DATABASE.is_file():
        parser.error(f"database non trovato: {DATABASE}")

    try:
        with sqlite3.connect(DATABASE) as connessione:
            risultati = connessione.execute("""
                SELECT CAST(substr(time, 6, 2) AS INTEGER) AS mese,
                       AVG(temperature_2m_max),
                       AVG(temperature_2m_min),
                       AVG(temperature_2m_mean)
                FROM meteodata
                WHERE time BETWEEN ? AND ?
                GROUP BY mese
                ORDER BY mese
            """, (f"{args.anno_inizio:04d}-01-01", f"{args.anno_fine:04d}-12-31")).fetchall()
    except sqlite3.Error as errore:
        parser.error(f"impossibile leggere il database: {errore}")
    if not risultati:
        parser.error("nessun dato presente per gli anni indicati")

    medie = {mese: valori for mese, *valori in risultati}
    mesi = range(1, 13)
    serie = (
        (0, "Temperatura massima", "#c0392b"),
        (1, "Temperatura minima", "#2980b9"),
        (2, "Temperatura media", "#2e8b57"),
    )

    fig, ax = plt.subplots(figsize=(11, 6))
    for indice, etichetta, colore in serie:
        valori = [medie.get(mese, [None] * 3)[indice] for mese in mesi]
        ax.plot(mesi, valori, marker="o", linewidth=2, label=etichetta, color=colore)

    ax.set_xticks(list(mesi), MESI)
    ax.set_xlabel("Mese")
    ax.set_ylabel("Temperatura media mensile (°C)")
    ax.set_title(f"Temperature medie mensili · {args.anno_inizio}–{args.anno_fine}")
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()

    destinazione = Path(__file__).with_name(
        f"grafico_meteo_{args.anno_inizio}_{args.anno_fine}.png"
    )
    fig.savefig(destinazione, dpi=160)
    plt.close(fig)
    print(f"Grafico salvato in {destinazione}")


if __name__ == "__main__":
    main()
