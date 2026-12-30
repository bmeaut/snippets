import matplotlib.pyplot as plt
import numpy as np

data = {"workflow": ["Szenzormérés", "Kalibráció", "Vízhiány becslése", "Öntözési döntés", "Visszamérés"]}

OUTPUT = "ontozasi_ciklus.png"

plt.figure(figsize=(4.8, 3.2))
plt.style.use({
    'font.family': 'DejaVu Sans',
    'axes.facecolor': '#FFFFFF',
    'text.color': '#222222',
    'xtick.color': '#222222',
    'ytick.color': '#222222',
    'axes.edgecolor': 'none',
    'grid.color': '#D9D9D9',
    'grid.linewidth': 0.5,
})

# Színpaletta
colors = ["#0072B2", "#E69F00", "#009E73"]

# Adatok a folyamatábrához
steps = data["workflow"]
n_steps = len(steps)
angles = np.linspace(0, 360, n_steps, endpoint=False).tolist()  # Körkörös elrendezéshez

# Ábra elemei
plt.gca().set_aspect('equal')
plt.xlim(-1, 1)
plt.ylim(-1, 1)

for i in range(n_steps):
    angle = np.radians(angles[i])
    x = np.cos(angle)
    y = np.sin(angle)
    plt.text(x, y, steps[i], ha='left', va='center', fontsize=11, fontweight='bold')

    if i < n_steps - 1:
        next_angle = np.radians(angles[i+1])
        next_x = np.cos(next_angle)
        next_y = np.sin(next_angle)
        plt.plot([x, next_x], [y, next_y], color=colors[i % len(colors)], linewidth=1.8, markerSize=4.5)

# Körfolyamat lezárása (vissza a kiinduló lépéshez)
plt.plot([np.cos(np.radians(angles[-1])), np.cos(np.radians(angles[0]))], [np.sin(np.radians(angles[-1])), np.sin(np.radians(angles[0]))], color=colors[-1 % len(colors)], linewidth=1.8, markerSize=4.5)

# Tengely címek és beosztás
plt.xlabel("Tengelyfelirat", fontsize=9.5)
plt.ylabel("Tengelyfelirat", fontsize=9.5)
plt.tick_params(axis='both', which='major', labelsize=8.5)

# Jelmagyarázat (nem szükséges, mert nincs jelölés)
# plt.legend()  # Ezt kivehettük, mivel a vonalak nem jelölik semmit

plt.title("Öntözési Ciklus", fontsize=11, fontweight='bold')
plt.tight_layout()
plt.savefig(OUTPUT, dpi=200)
