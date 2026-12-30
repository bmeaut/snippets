import matplotlib.pyplot as plt
import numpy as np

data = {"depths": ["10 cm", "30 cm", "50 cm", "70 cm"], "months": ["máj.", "jún.", "júl.", "aug.", "szept."], "soil": [[29.7, 24.7, 16.8, 18.2, 23.4], [32.7, 26.0, 19.0, 21.0, 27.2], [35.3, 29.3, 21.2, 23.3, 30.7], [38.1, 30.0, 25.4, 25.7, 32.6]]}

OUTPUT = "heatmap_soil_moisture.png"

plt.figure(figsize=(10, 6))
plt.imshow(data["soil"], cmap="viridis", aspect="auto")
plt.colorbar(label="Talajnedvesség (%)")
plt.yticks(np.arange(len(data["depths"])), data["depths"])
plt.xticks(np.arange(len(data["months"])), data["months"])

for i in range(len(data["depths"])):
    for j in range(len(data["months"])):
        plt.text(j, i, f"{data['soil'][i][j]:.1f}", ha="center", va="center", color="w")

plt.xlabel("Hónap")
plt.ylabel("Mélység (cm)")
plt.title("Talajnedvesség mélység és hónap szerint")
plt.tight_layout()
plt.savefig(OUTPUT)
