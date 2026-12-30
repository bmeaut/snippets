import matplotlib.pyplot as plt

data = {"workflow": ["Szenzormérés", "Kalibráció", "Vízhiány becslése", "Öntözési döntés", "Visszamérés"]}
OUTPUT = "ontozesi_ciklus.png"

plt.figure(figsize=(8, 6))

# Körfolyamat létrehozása
angles = [i / len(data["workflow"]) * 2 * plt.pi for i in range(len(data["workflow"]))]
plt.axes().set_aspect('equal')

# Szögek rajzolása
for i in range(len(data["workflow"])):
    plt.text(0, 0, data["workflow"][i], ha='center', va='center', rotation=angles[i] * 180 / plt.pi)

# Nyilak rajzolása
for i in range(len(data["workflow"])):
    next_i = (i + 1) % len(data["workflow"])
    plt.arrow(0, 0, 0.5 * plt.cos(angles[i]), 0.5 * plt.sin(angles[i]), head_width=0.1, head_length=0.2, fc='black', ec='black')

# Kör rajzolása (opcionális)
plt.plot([plt.cos(angle) for angle in angles], [plt.sin(angle) for angle in angles], 'r-', lw=1)


plt.title("Öntözési Ciklus")
plt.axis('off')  # Tengelyek elrejtése

plt.savefig(OUTPUT)
