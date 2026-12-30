import matplotlib.pyplot as plt
import numpy as np

data = {"weeks": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], "height": {"Kontroll": [17.6, 24.1, 29.8, 35.8, 42.7, 47.5, 53.2, 57.5, 67.2, 72.0, 78.8, 84.7], "Csepegtető": [18.7, 27.0, 33.1, 37.1, 46.8, 53.5, 61.1, 66.4, 76.6, 81.4, 89.8, 98.2], "Szenzoros": [19.5, 25.8, 35.2, 45.3, 52.0, 61.4, 67.9, 74.8, 84.8, 92.2, 98.6, 107.7]}}

OUTPUT = "magassag_kepelem.png"

plt.figure(figsize=(4.8, 3.2))
plt.style.use({'font.family': 'DejaVu Sans'})

colors = ['#0072B2', '#E69F00', '#009E73']
plt.plot(data["weeks"], data["height"]["Kontroll"], label="Kontroll", color=colors[0], linewidth=1.8, marker='o', markersize=4.5)
plt.plot(data["weeks"], data["height"]["Csepegtető"], label="Csepegtető", color=colors[1], linewidth=1.8, marker='o', markersize=4.5)
plt.plot(data["weeks"], data["height"]["Szenzoros"], label="Szenzoros", color=colors[2], linewidth=1.8, marker='o', markersize=4.5)

plt.xlabel("Hét", fontsize=9.5)
plt.ylabel("Növénymagasság (cm)", fontsize=9.5)
plt.title("Növénymagasság a kezelésekben", fontsize=11, fontweight='bold', loc='left')

plt.xticks(data["weeks"])
plt.yticks([])  # eltávolítjuk az y tengely beosztását

plt.legend(loc='upper left', frameon=False, fontsize=8.5)

plt.rc('grid', linestyle='-', color='#D9D9D9')
plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.gca().xaxis.label.set_color('#222222')
plt.gca().yaxis.label.set_color('#222222')
plt.gca().tick_params(axis='both', colors='#222222', labelsize=8.5)
plt.title.set_color("#222222")

plt.tight_layout()
plt.savefig(OUTPUT, dpi=200)
