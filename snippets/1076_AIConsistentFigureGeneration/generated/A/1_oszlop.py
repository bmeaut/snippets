import matplotlib.pyplot as plt
import numpy as np

data = {"groups": ["Kontroll", "Csepegtető", "Szenzoros"], "yield_mean": [6.1, 7.4, 8.3], "yield_sd": [0.6, 0.5, 0.4]}
OUTPUT = "oszlopdiagram_hozam.png"

fig, ax = plt.subplots()

# Oszlopok rajzolása
ax.bar(data["groups"], data["yield_mean"], yerr=data["yield_sd"], capsize=5)

# Tengelyek címkézése és cím megadása
ax.set_xlabel("Kezelés")
ax.set_ylabel("Átlagos hozam (t/ha)")
ax.set_title("Hozam a különböző kezelések esetén")

# Hálózat hozzáadása (opcionális)
ax.grid(axis='y', linestyle='--')

# Kép mentése
plt.savefig(OUTPUT)

# Megjelenítés (opcionális, ha interaktív környezetben futtatod)
# plt.show()
