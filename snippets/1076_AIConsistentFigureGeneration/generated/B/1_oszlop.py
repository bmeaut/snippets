import matplotlib.pyplot as plt
import numpy as np

data = {"groups": ["Kontroll", "Csepegtető", "Szenzoros"], "yield_mean": [6.1, 7.4, 8.3], "yield_sd": [0.6, 0.5, 0.4]}
OUTPUT = "oszlopdiagram.png"

plt.figure(figsize=(4.8, 3.2))
plt.style.use('default')  # Visszaállítjuk a stílust, hogy biztosan megfeleljen a követelményeknek

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.labelcolor'] = '#222222'
plt.rcParams['xtick.color'] = '#222222'
plt.rcParams['ytick.color'] = '#222222'
plt.rcParams['font.size'] = 8.5
plt.rcParams['legend.fontsize'] = 8.5
plt.rcParams['lines.linewidth'] = 1.8
plt.rcParams['patch.linewidth'] = 1.8
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.edgecolor'] = 'white'
plt.rcParams['axes.titlesize'] = 11

x = np.arange(len(data["groups"]))
yerr = data["yield_sd"]

colors = ["#0072B2", "#E69F00", "#009E73"]

plt.bar(x, data["yield_mean"], yerr=yerr, capsize=5, color=colors)
plt.title("Átlagos hozam (t/ha) kezelésenként", fontsize=11, fontweight='bold', loc='left')
plt.xlabel("Kezelés")
plt.ylabel("Hozam (t/ha)")
plt.xticks(x, data["groups"])

plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.grid(axis='y', linestyle='--', color='#D9D9D7')


plt.legend(loc='upper left', frameon=False)

plt.tight_layout()
plt.savefig(OUTPUT, dpi=200)
