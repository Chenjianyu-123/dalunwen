import os
import numpy as np
from typing import Dict, List, Tuple, Optional
from scipy.interpolate import interp1d
import json


class CSVDataLoader:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.data_cache: Dict[str, np.ndarray] = {}
        self.interpolators: Dict[str, interp1d] = {}
        self._load_all_data()

    def _load_all_data(self):
        csv_files = {
            "puncture_skin": "穿刺阶段（皮肤组织，锥形针）.csv",
            "puncture_muscle": "肌肉穿刺阶段（锥形针）.csv",
            "puncture_tendon": "肌腱穿刺阶段（锥形针）.csv",
            "tighten_skin": "收紧阶段（皮肤组织，线性至撕裂）.csv",
            "tighten_muscle": "肌肉收紧阶段（撕裂）.csv",
            "tighten_tendon": "肌腱收紧阶段（撕裂）.csv",
            "lead_skin": "引线阶段（尼龙线-皮肤，Stribeck摩擦）.csv",
            "lead_muscle": "肌肉引线阶段（尼龙线-肌肉）.csv",
            "lead_tendon": "肌腱引线阶段（尼龙线-肌腱）.csv",
            "knot_skin": "打结阶段（方结，聚酯线）.csv",
            "knot_muscle": "肌肉打结阶段（方结，聚酯线）.csv",
            "knot_tendon": "肌腱打结阶段（方结，聚酯线）.csv"
        }

        for key, filename in csv_files.items():
            filepath = os.path.join(self.data_dir, filename)
            if os.path.exists(filepath):
                self.data_cache[key] = self._load_csv(filepath)
                self._create_interpolator(key)

    def _load_csv(self, filepath: str) -> np.ndarray:
        data = []
        with open(filepath, 'r', encoding='utf-8') as f:
            header = f.readline().strip()
            for line in f:
                if line.strip():
                    values = line.strip().split(',')
                    try:
                        numeric_values = [float(v) for v in values if v.strip()]
                        if numeric_values:
                            data.append(numeric_values)
                    except ValueError:
                        continue
        return np.array(data) if data else np.array([[0, 0]])

    def _create_interpolator(self, key: str):
        data = self.data_cache[key]
        x_col = data[:, 0]
        y_col = data[:, 1]
        self.interpolators[key] = interp1d(
            x_col, y_col, kind='linear',
            bounds_error=False, fill_value=(y_col[0], y_col[-1])
        )

    def get_puncture_force(self, tissue: str, depth: float) -> float:
        key_map = {"皮肤": "puncture_skin", "肌肉": "puncture_muscle", "肌腱": "puncture_tendon"}
        key = key_map.get(tissue, "puncture_skin")
        if key in self.interpolators:
            return float(self.interpolators[key](depth))
        return 0.0

    def get_tighten_force(self, tissue: str, displacement: float) -> float:
        key_map = {"皮肤": "tighten_skin", "肌肉": "tighten_muscle", "肌腱": "tighten_tendon"}
        key = key_map.get(tissue, "tighten_skin")
        if key in self.interpolators:
            return float(self.interpolators[key](displacement))
        return 0.0

    def get_lead_friction(self, tissue: str, velocity: float) -> float:
        key_map = {"皮肤": "lead_skin", "肌肉": "lead_muscle", "肌腱": "lead_tendon"}
        key = key_map.get(tissue, "lead_skin")
        if key in self.interpolators:
            return float(self.interpolators[key](velocity))
        return 0.0

    def get_knot_force(self, tissue: str, displacement: float) -> float:
        key_map = {"皮肤": "knot_skin", "肌肉": "knot_muscle", "肌腱": "knot_tendon"}
        key = key_map.get(tissue, "knot_skin")
        if key in self.interpolators:
            return float(self.interpolators[key](displacement))
        return 0.0

    def get_puncture_data(self, tissue: str) -> np.ndarray:
        key_map = {"皮肤": "puncture_skin", "肌肉": "puncture_muscle", "肌腱": "puncture_tendon"}
        key = key_map.get(tissue, "puncture_skin")
        return self.data_cache.get(key, np.array([]))

    def get_tighten_data(self, tissue: str) -> np.ndarray:
        key_map = {"皮肤": "tighten_skin", "肌肉": "tighten_muscle", "肌腱": "tighten_tendon"}
        key = key_map.get(tissue, "tighten_skin")
        return self.data_cache.get(key, np.array([]))

    def get_lead_data(self, tissue: str) -> np.ndarray:
        key_map = {"皮肤": "lead_skin", "肌肉": "lead_muscle", "肌腱": "lead_tendon"}
        key = key_map.get(tissue, "lead_skin")
        return self.data_cache.get(key, np.array([]))

    def get_knot_data(self, tissue: str) -> np.ndarray:
        key_map = {"皮肤": "knot_skin", "肌肉": "knot_muscle", "肌腱": "knot_tendon"}
        key = key_map.get(tissue, "knot_skin")
        return self.data_cache.get(key, np.array([]))

    def get_data_range(self, key: str) -> Tuple[float, float]:
        if key in self.data_cache:
            data = self.data_cache[key]
            return float(data[0, 0]), float(data[-1, 0])
        return 0.0, 1.0
