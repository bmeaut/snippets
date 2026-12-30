import matplotlib.pyplot as plt
import numpy as np

data = {"depths": ["10 cm", "30 cm", "50 cm", "70 cm"], "months": ["máj.", "jún.", "júl.", "aug.", "szept."], "soil": [[29.7, 24.7, 16.8, 18.2, 23.4], [32.7, 26.0, 19.0, 21.0, 27.2], [35.3, 29.3, 21.2, 23.3, 30.7], [38.1, 30.0, 25.4, 25.7, 32.6]]}

OUTPUT = "soil_moisture_heatmap.png"

plt.figure(figsize=(4.8, 3.2))
plt.pcolormesh(np.array(data["soil"]).T, cmap='viridis', vmin=0, vmax=100)  # Feltételezem, hogy a nedvességtartalom 0-100% között van

cbar = plt.colorbar()
cbar.ax.tick_params(labelsize=8.5)

plt.title("Talajnedvesség mélység és hónap szerint", fontsize=11, fontweight='bold', loc='left')
plt.xlabel("Hónap", fontsize=9.5)
plt.ylabel("Mélység (cm)", fontsize=9.5)

plt.yticks(np.arange(len(data["depths"])), data["depths"])
plt.xticks(np.arange(len(data["months"])), data["months"])

plt.tick_params(axis='both', which='major', width=1.8, labelsize=8.5)
plt.rcParams['font.family'] = 'DejaVu Sans'  # Betűtípus beállítása

for i in range(len(data["soil"])):
    for j in range(len(data["soil"][i])):
        plt.text(j, i, f"{data['soil'][i][j]:.1f}", ha="center", va="center", color="#222222", fontsize=8)

plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.gca().xaxis.grid(True, linestyle='-', color='#D9D9D9')
plt.gca().yaxis.grid(True, linestyle='-', color='#D9D9D9')

plt.tight_layout()
plt.savefig(OUTPUT, dpi=200)
