import matplotlib.pyplot as plt
import numpy as np

data = {"water_use": {"Kontroll": [540.0, 518.9, 557.9, 489.9, 517.5, 441.6, 467.6, 511.2, 448.2, 545.7, 575.0, 464.2, 447.4, 554.9, 560.4, 508.6, 574.7, 576.7, 551.1, 561.0, 639.1, 500.0, 511.6, 529.1, 493.2, 415.1, 517.3, 507.0, 487.9, 525.8], "Csepegtető": [462.4, 417.8, 468.0, 417.3, 444.1, 447.1, 408.4, 428.3, 366.7, 419.9, 445.1, 405.3, 363.1, 406.5, 469.0, 432.0, 517.5, 422.1, 389.8, 408.2, 449.6, 411.6, 454.7, 446.9, 400.5, 483.7, 413.5, 441.0, 406.7, 427.2], "Szenzoros": [346.6, 335.7, 309.8, 378.2, 333.3, 325.5, 318.6, 265.1, 364.1, 399.6, 404.6, 345.6, 413.1, 397.8, 403.0, 336.3, 320.6, 393.2, 349.6, 345.7, 347.2, 379.2, 392.8, 383.3, 348.7, 349.8, 361.9, 368.8, 422.3, 287.8]}}

OUTPUT = "vizfelhasznalas_dobozdiagram.png"

colors = ["#0072B2", "#E69F00", "#009E73"]
font = "DejaVu Sans"

data_values = [data["water_use"]["Kontroll"], data["water_use"]["Csepegtető"], data["water_use"]["Szenzoros"]]
labels = ["Kontroll", "Csepegtető", "Szenzoros"]

plt.figure(figsize=(4.8, 3.2))
plt.boxplot(data_values, patch_artist=True, showfliers=False, labels=labels)

plt.title("Szezonális vízfelhasználás (mm)", fontsize=11, fontweight="bold", loc="left")
plt.xlabel("Kezelés", fontsize=9.5)
plt.ylabel("Vízfelhasználás (mm)", fontsize=9.5)

plt.tick_params(axis='x', labelsize=8.5)
plt.tick_params(axis='y', labelsize=8.5)

for patch in plt.boxplot(data_values, patch_artist=True, showfliers=False)[1:]:
    patch.set_facecolor(colors[labels.index(patch.get_label())])

plt.gca().spines['top'].set_visible(False)
plt.gca().spines['right'].set_visible(False)
plt.gca().xaxis.grid(True, linestyle='--', color='#D9D9D9')
plt.gca().yaxis.grid(True, linestyle='--', color='#D9D9D9')

plt.legend(labels, loc="upper left", fontsize=8.5)

plt.savefig(OUTPUT, dpi=200, bbox_inches="tight")
