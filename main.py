"""Sila tiaže F = m * g pre 50 náhodných hmotností."""

import math
import random
import tkinter as tk
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

G = 9.81            # tiažové zrýchlenie [m/s^2]
POCET = 50          # počet náhodných hodnôt
M_MIN, M_MAX = 1, 100   # rozsah hmotnosti [kg]


# ---------- práca s hodnotami a výpočet ----------

def generuj_hmotnosti():
    """Vráti zoznam náhodných hmotností v kg."""
    return [round(random.uniform(M_MIN, M_MAX), 2) for _ in range(POCET)]


def sila_tiaze(m):
    """F = m * g, výsledok v newtonoch."""
    return m * G


def statistika(hodnoty):
    """Vráti minimum, maximum a priemer."""
    return min(hodnoty), max(hodnoty), sum(hodnoty) / len(hodnoty)


def nacitaj_cislo(text):
    """Prevedie text na nezáporné číslo (povolí aj desatinnú čiarku)."""
    cislo = float(text.strip().replace(",", "."))
    if not math.isfinite(cislo) or cislo < 0:
        raise ValueError("Hmotnosť musí byť nezáporné číslo.")
    return cislo


# ---------- grafické rozhranie ----------

class Aplikacia:
    def __init__(self, okno):
        self.okno = okno
        okno.title("Sila tiaže  F = m · g")
        okno.geometry("1100x650")
        okno.minsize(950, 550)

        self.hmotnosti = []

        # stĺpec 0 = graf (rozťahuje sa), stĺpec 1 = panel (pevný)
        okno.columnconfigure(0, weight=1)
        okno.rowconfigure(0, weight=1)

        self.vytvor_graf()
        self.vytvor_panel()
        self.nove_hodnoty()

    def vytvor_graf(self):
        self.figura = Figure(figsize=(7, 5), dpi=100, layout="tight")
        self.os = self.figura.add_subplot()
        self.platno = FigureCanvasTkAgg(self.figura, master=self.okno)
        self.platno.get_tk_widget().grid(row=0, column=0, sticky="nsew")

    def vytvor_panel(self):
        panel = ttk.Frame(self.okno, padding=15)
        panel.grid(row=0, column=1, sticky="ns")

        ttk.Button(panel, text="Generovať nové hodnoty",
                   command=self.nove_hodnoty).grid(row=0, column=0, sticky="ew")
        ttk.Button(panel, text="Zoradiť od najmenšej",
                   command=self.zorad).grid(row=1, column=0, sticky="ew", pady=5)

        # Labely majú pevnú šírku (width), preto sa pri zmene čísel nehýbu.
        self.label_hmotnost = self.vytvor_ramcek(panel, 2, "Hmotnosť m")
        self.label_sila = self.vytvor_ramcek(panel, 3, "Sila tiaže F")

        vypocet = ttk.LabelFrame(panel, text="Výpočet pre vlastné číslo", padding=10)
        vypocet.grid(row=4, column=0, sticky="ew", pady=10)

        ttk.Label(vypocet, text="Zadajte hmotnosť m [kg]:").grid(sticky="w")
        self.vstup = ttk.Entry(vypocet)
        self.vstup.grid(sticky="ew", pady=5)
        self.vstup.bind("<Return>", lambda udalost: self.vypocitaj())
        ttk.Button(vypocet, text="Vypočítať F",
                   command=self.vypocitaj).grid(sticky="ew")
        self.label_vysledok = ttk.Label(vypocet, text="F = –", width=28, anchor="w")
        self.label_vysledok.grid(sticky="w", pady=(8, 0))
        vypocet.columnconfigure(0, weight=1)

    def vytvor_ramcek(self, rodic, riadok, nadpis):
        ramcek = ttk.LabelFrame(rodic, text=nadpis, padding=10)
        ramcek.grid(row=riadok, column=0, sticky="ew", pady=(10, 0))
        label = ttk.Label(ramcek, width=28, anchor="w", justify="left")
        label.grid(sticky="w")
        return label

    def nove_hodnoty(self):
        self.hmotnosti = generuj_hmotnosti()
        self.obnov()

    def zorad(self):
        self.hmotnosti = sorted(self.hmotnosti)
        self.obnov()

    def obnov(self):
        """Prepočíta sily, vypíše štatistiku a prekreslí graf."""
        sily = [sila_tiaze(m) for m in self.hmotnosti]

        m_min, m_max, m_avg = statistika(self.hmotnosti)
        f_min, f_max, f_avg = statistika(sily)
        self.label_hmotnost.config(
            text=f"Maximum: {m_max:.2f} kg\n"
                 f"Minimum: {m_min:.2f} kg\n"
                 f"Priemer: {m_avg:.2f} kg")
        self.label_sila.config(
            text=f"Maximum: {f_max:.2f} N\n"
                 f"Minimum: {f_min:.2f} N\n"
                 f"Priemer: {f_avg:.2f} N")

        poradie = range(1, len(self.hmotnosti) + 1)
        self.os.clear()
        self.os.plot(poradie, self.hmotnosti, color="blue", marker="o",
                     markersize=3, label="Hmotnosť m [kg] – pôvodné")
        self.os.plot(poradie, sily, color="red", marker="o",
                     markersize=3, label="Sila tiaže F [N] – vypočítané")
        self.os.set_title("Pôvodné a vypočítané hodnoty")
        self.os.set_xlabel("Poradie hodnoty")
        self.os.set_ylabel("Hodnota (kg / N)")
        self.os.set_ylim(0, M_MAX * G * 1.2)   # pevná mierka, miesto na legendu
        self.os.grid(True, alpha=0.3)
        self.os.legend(loc="upper left")
        self.platno.draw()

    def vypocitaj(self):
        try:
            m = nacitaj_cislo(self.vstup.get())
        except ValueError:
            messagebox.showerror("Chyba", "Zadajte nezáporné číslo, napr. 12,5")
            return
        self.label_vysledok.config(text=f"F = {sila_tiaze(m):.6g} N")


if __name__ == "__main__":
    okno = tk.Tk()
    Aplikacia(okno)
    okno.mainloop()
