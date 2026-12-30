import matplotlib.pyplot as plt
import numpy as np

data = {"moisture": [21.6, 17.7, 33.9, 25.3, 30.7, 30.4, 22.1, 25.3, 20.1, 24.6, 16.7, 31.4, 28.3, 34.6, 14.7, 29.1, 14.0, 36.7, 29.1, 35.0, 34.2, 22.4, 32.3, 18.8, 23.8, 35.6, 26.8, 29.7, 36.7, 24.1, 28.0, 26.2, 35.9, 24.4, 25.2, 32.3, 25.9, 30.8, 23.2, 36.9, 33.0, 23.4, 25.5, 30.1, 12.3], "plot_yield": [7.43, 6.22, 9.52, 8.12, 8.56, 8.56, 7.21, 8.19, 6.82, 7.16, 6.68, 8.43, 8.55, 8.64, 5.75, 8.1, 6.0, 9.0, 8.12, 8.2, 9.05, 6.56, 8.59, 6.23, 6.77, 9.6, 7.84, 8.35, 9.98, 7.45, 8.81, 7.28, 9.39, 6.97, 7.1, 8.7, 7.75, 8.93, 7.56, 9.23, 8.48, 7.18, 6.8, 9.52, 5.5]}

OUTPUT = "scatter_plot.png"

plt.figure(figsize=(4.8, 3.2))
plt.rc('font', family='DejaVu Sans')

# Színpaletta
color1 = '#0072B2'
color2 = '#E69F00'
color3 = '#009E73'

x = data["moisture"]
y = data["plot_yield"]

# Lineáris illesztés
z = np.polyfit(x, y, 1)
p = np.poly1d(z)
plt.plot(x, p(x), color=color2, linewidth=1.8)

# Pontdiagram
plt.scatter(x, y, s=4.5, color=color1)

plt.xlabel("Talajnedvesség (térf.)", fontsize=9.5)
plt.ylabel("Parcellahozam (t/ha)", fontsize=9.5)
plt.title("Talajnedvesség és parcellahozam", fontsize=11, fontweight='bold', loc='left')

plt.tick_params(axis='both', which='major', labelsize=8.5)
plt.grid(axis='y', linestyle='--', color='#D9D9D9')
plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.gca().xaxis.label.set_color("#222222")
plt.gca().yaxis.label.set_color("#222222")
plt.gca().tick_params(axis='x', colors="#222222")
plt.gca().tick_params(axis='y', colors="#222222")
plt.gca().spines['bottom'].set_color("#222222")
plt.gca().spines['left'].set_color("#222222")

plt.savefig(OUTPUT, dpi=200)
