import matplotlib.pyplot as plt

data = {"weeks": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], "height": {"Kontroll": [17.6, 24.1, 29.8, 35.8, 42.7, 47.5, 53.2, 57.5, 67.2, 72.0, 78.8, 84.7], "Csepegtető": [18.7, 27.0, 33.1, 37.1, 46.8, 53.5, 61.1, 66.4, 76.6, 81.4, 89.8, 98.2], "Szenzoros": [19.5, 25.8, 35.2, 45.3, 52.0, 61.4, 67.9, 74.8, 84.8, 92.2, 98.6, 107.7]}}

OUTPUT = "plant_height_over_weeks.png"

plt.figure(figsize=(10, 6))
plt.plot(data["weeks"], data["height"]["Kontroll"], label="Kontroll")
plt.plot(data["weeks"], data["height"]["Csepegtető"], label="Csepegtető")
plt.plot(data["weeks"], data["height"]["Szenzoros"], label="Szenzoros")

plt.xlabel("Hét")
plt.ylabel("Növénymagasság (cm)")
plt.title("Növénymagasság a három kezelésben 12 héten át")
plt.legend()
plt.grid(True)
plt.savefig(OUTPUT)
