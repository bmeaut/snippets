"""Közös szintetikus adatkészlet egy kitalált öntözési kísérlethez."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(1076)
groups = ["Kontroll", "Csepegtető", "Szenzoros"]

moisture = rng.uniform(12, 38, 45)
data = {
    "groups": groups,
    "yield_mean": [6.1, 7.4, 8.3],
    "yield_sd": [0.6, 0.5, 0.4],
    "weeks": list(range(1, 13)),
    "height": {g: np.round(12 + k * np.arange(1, 13) + rng.normal(0, 1.2, 12), 1).tolist()
               for g, k in zip(groups, (6.0, 7.1, 8.0))},
    "moisture": np.round(moisture, 1).tolist(),
    "plot_yield": np.round(3.5 + 0.16 * moisture + rng.normal(0, 0.5, 45), 2).tolist(),
    "depths": ["10 cm", "30 cm", "50 cm", "70 cm"],
    "months": ["máj.", "jún.", "júl.", "aug.", "szept."],
    "soil": np.round(np.array([30, 24, 17, 19, 25]) + np.arange(4)[:, None] * 2.4 + rng.normal(0, 1, (4, 5)), 1).tolist(),
    "water_use": {g: np.round(rng.normal(m, s, 30), 1).tolist()
                  for g, m, s in zip(groups, (520, 430, 360), (45, 35, 30))},
    "workflow": ["Szenzormérés", "Kalibráció", "Vízhiány becslése", "Öntözési döntés", "Visszamérés"],
}

(ROOT / "data").mkdir(exist_ok=True)
(ROOT / "data" / "study.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
