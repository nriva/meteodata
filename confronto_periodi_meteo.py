"""Confronta le temperature medie mensili di tutti i decenni nel database."""

from pathlib import Path
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DATABASE = Path(__file__).with_name("meteodata.db")
MESI = (
    "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
    "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre",
)
def main() -> None:
    if not DATABASE.is_file():
        raise SystemExit(f"Database non trovato: {DATABASE}")

    try:
        with sqlite3.connect(DATABASE) as connessione:
            estremi = connessione.execute(
                "SELECT MIN(time), MAX(time) FROM meteodata"
            ).fetchone()
            risultati = connessione.execute("""
                SELECT CAST(substr(time, 1, 4) AS INTEGER) / 10 * 10 AS decennio,
                       CAST(substr(time, 6, 2) AS INTEGER) AS mese,
                       AVG(temperature_2m_mean)
                FROM meteodata
                GROUP BY decennio, mese
                ORDER BY decennio, mese
            """).fetchall()
    except sqlite3.Error as errore:
        raise SystemExit(f"Impossibile creare il grafico: {errore}") from errore
    if not risultati:
        raise SystemExit("Il database non contiene dati meteo")

    primo_anno = int(estremi[0][:4])
    ultimo_anno = int(estremi[1][:4])
    medie = {}
    for decennio, mese, valore in risultati:
        medie.setdefault(decennio, {})[mese] = valore

    fig, ax = plt.subplots(figsize=(12, 6))
    for decennio, valori_mensili in medie.items():
        fine = min(decennio + 9, ultimo_anno)
        valori = [valori_mensili.get(mese, float("nan")) for mese in range(1, 13)]
        ax.plot(
            range(1, 13), valori, marker="o", linewidth=2,
            label=f"{decennio}–{fine}",
        )

    ax.set_xticks(range(1, 13), MESI, rotation=30, ha="right")
    ax.set_xlabel("Mese")
    ax.set_ylabel("Temperatura media mensile (°C)")
    ax.set_title("Temperatura media mensile per periodo")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(title="Periodo", ncol=2)
    fig.tight_layout()
    destinazione = Path(__file__).with_name(
        f"confronto_periodi_{primo_anno}_{ultimo_anno}.png"
    )
    fig.savefig(destinazione, dpi=160)
    plt.close(fig)
    print(f"Grafico salvato in {destinazione}")


if __name__ == "__main__":
    main()
