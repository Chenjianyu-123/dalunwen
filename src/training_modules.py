import numpy as np
from typing import List, Dict, Tuple, Optional
import json
from datetime import datetime

FORCE_FLUCTUATION_MIN = 0.01
FORCE_FLUCTUATION_MAX = 0.10
ENABLE_FLUCTUATION = True

def set_fluctuation_enabled(enabled: bool):
    global ENABLE_FLUCTUATION
    ENABLE_FLUCTUATION = enabled

def apply_force_fluctuation(force: float) -> float:
    if not ENABLE_FLUCTUATION:
        return force
    fluctuation = np.random.uniform(FORCE_FLUCTUATION_MIN, FORCE_FLUCTUATION_MAX)
    return force * (1 + np.random.uniform(-fluctuation, fluctuation))


class SutureModule:
    def __init__(self, data_loader, tissue: str = "皮肤", difficulty: int = 1):
        self.data_loader = data_loader
        self.tissue = tissue
        self.difficulty = difficulty
        self.stitch_distances: List[float] = []
        self.tension_forces: List[float] = []
        self.timestamps: List[float] = []
        self.start_time = None
        self.completed = False
        self.damage_occurred = False
        self.uniformity_score = 0.0
        self.damage_rate = 0.0

        self._init_params()

    def _init_params(self):
        difficulty_params = {
            1: {"stitches": 3, "path": "直线"},
            2: {"stitches": 5, "path": "曲线"},
            3: {"stitches": 7, "path": "复杂曲线"}
        }
        params = difficulty_params.get(self.difficulty, difficulty_params[1])
        self.target_stitches = params["stitches"]
        self.path_type = params["path"]
        self.F_max = 0.8

    def start(self):
        self.start_time = datetime.now()
        self.stitch_distances = []
        self.tension_forces = []
        self.timestamps = []
        self.completed = False

    def add_stitch(self, distance: float, force: float, timestamp: float):
        force_with_fluctuation = apply_force_fluctuation(force)
        self.stitch_distances.append(distance)
        self.tension_forces.append(force_with_fluctuation)
        self.timestamps.append(timestamp)

        if force_with_fluctuation > self.F_max:
            self.damage_occurred = True

        if len(self.stitch_distances) >= self.target_stitches:
            self.completed = True
            self._calculate_metrics()

    def _calculate_metrics(self):
        if len(self.stitch_distances) < 2:
            return

        distances = np.array(self.stitch_distances)
        mean_dist = np.mean(distances)
        if mean_dist > 0:
            deviation = np.sum(np.abs(distances - mean_dist)) / (len(distances) * mean_dist)
            self.uniformity_score = max(0.0, 1.0 - deviation)
        else:
            self.uniformity_score = 0.0

        forces = np.array(self.tension_forces)
        damage_count = np.sum(forces > self.F_max)
        self.damage_rate = damage_count / len(forces) if len(forces) > 0 else 0.0

    def calculate_tension_force(self, I4: float, mu_f: float = 1.0, b_f: float = 2.0, r: float = 0.3) -> float:
        I4 = max(1.0, I4)
        F_pull = mu_f * (I4 - 1) * np.exp(b_f * (I4 - 1) ** 2) * np.pi * r ** 2
        return F_pull

    def get_tension_curve(self) -> Tuple[np.ndarray, np.ndarray]:
        if not self.timestamps or not self.tension_forces:
            return np.array([]), np.array([])
        return np.array(self.timestamps), np.array(self.tension_forces)

    def get_report(self) -> Dict:
        duration = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        return {
            "module": "suture",
            "tissue": self.tissue,
            "difficulty": self.difficulty,
            "completion_time": duration,
            "total_stitches": len(self.stitch_distances),
            "target_stitches": self.target_stitches,
            "uniformity_score": round(self.uniformity_score, 3),
            "damage_rate": round(self.damage_rate, 3),
            "completed": self.completed
        }


class KnotModule:
    def __init__(self, data_loader, tissue: str = "皮肤", difficulty: int = 1):
        self.data_loader = data_loader
        self.tissue = tissue
        self.difficulty = difficulty
        self.torques: List[float] = []
        self.timestamps: List[float] = []
        self.cumulative_angle = 0.0
        self.start_time = None
        self.completed = False
        self.stability_score = 0.0
        self.tension_fluctuation = 0.0

        self._init_params()

    def _init_params(self):
        difficulty_params = {
            1: {"type": "单结", "angle": 360, "time_limit": 60},
            2: {"type": "双结", "angle": 720, "time_limit": 90},
            3: {"type": "外科结", "angle": 1080, "time_limit": 120}
        }
        params = difficulty_params.get(self.difficulty, difficulty_params[1])
        self.knot_type = params["type"]
        self.target_angle = params["angle"]
        self.time_limit = params["time_limit"]
        self.m_max = 0.5

    def start(self):
        self.start_time = datetime.now()
        self.torques = []
        self.timestamps = []
        self.cumulative_angle = 0.0
        self.completed = False

    def add_rotation(self, angle_delta: float, torque: float, timestamp: float):
        self.cumulative_angle += angle_delta
        torque_with_fluctuation = apply_force_fluctuation(torque)
        self.torques.append(torque_with_fluctuation)
        self.timestamps.append(timestamp)

        if self.cumulative_angle >= self.target_angle:
            self.completed = True
            self._calculate_metrics()

    def _calculate_metrics(self):
        if not self.torques:
            return

        torques = np.array(self.torques)
        m_max = self.m_max

        if len(self.timestamps) > 1:
            dt = np.diff(self.timestamps)
            integral = np.sum((1 - np.abs(torques[:-1]) / m_max) * dt)
            self.stability_score = max(0.0, min(1.0, integral / (self.timestamps[-1] - self.timestamps[0])))
        else:
            self.stability_score = 1.0

        if len(self.torques) > 1:
            self.tension_fluctuation = float(np.var(self.torques))
        else:
            self.tension_fluctuation = 0.0

    def calculate_torque(self, EI1: float, EI2: float, GJ: float, dtheta_dt: float) -> float:
        return np.sqrt(EI1**2 + EI2**2 + GJ**2) * dtheta_dt

    def get_time_efficiency(self, actual_path_length: float, target_distance: float) -> float:
        if not self.timestamps:
            return 0.0
        T = self.timestamps[-1] - self.timestamps[0] if len(self.timestamps) > 1 else 1.0
        return (target_distance / actual_path_length) / T if actual_path_length > 0 else 0.0

    def get_torque_curve(self) -> Tuple[np.ndarray, np.ndarray]:
        if not self.timestamps or not self.torques:
            return np.array([]), np.array([])
        return np.array(self.timestamps), np.array(self.torques)

    def get_report(self) -> Dict:
        duration = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        return {
            "module": "knot",
            "tissue": self.tissue,
            "difficulty": self.difficulty,
            "knot_type": self.knot_type,
            "completion_time": duration,
            "cumulative_angle": round(self.cumulative_angle, 1),
            "target_angle": self.target_angle,
            "stability_score": round(self.stability_score, 3),
            "tension_fluctuation": round(self.tension_fluctuation, 4),
            "completed": self.completed
        }


class MoveObjectModule:
    def __init__(self, data_loader, difficulty: int = 1):
        self.data_loader = data_loader
        self.difficulty = difficulty
        self.object_size = 0.0
        self.target_position = (0.0, 0.0)
        self.current_position = (0.0, 0.0)
        self.grasp_force_history: List[float] = []
        self.velocity_history: List[float] = []
        self.timestamps: List[float] = []
        self.start_time = None
        self.completed = False
        self.grasp_success = False
        self.displacement_error = 0.0
        self.shake_rate = 0.0

        self._init_params()

    def _init_params(self):
        difficulty_params = {
            1: {"size": 1.5, "target": 5.0},
            2: {"size": 1.0, "target": 4.0},
            3: {"size": 0.6, "target": 3.0}
        }
        params = difficulty_params.get(self.difficulty, difficulty_params[1])
        self.object_size = params["size"]
        self.target_area = params["target"]

    def start(self):
        self.start_time = datetime.now()
        self.target_position = (np.random.uniform(-5, 5), np.random.uniform(-5, 5))
        self.current_position = (0.0, 0.0)
        self.grasp_force_history = []
        self.velocity_history = []
        self.timestamps = []
        self.completed = False
        self.grasp_success = False

    def update_position(self, x: float, y: float, timestamp: float):
        old_x, old_y = self.current_position
        self.current_position = (x, y)
        velocity = np.sqrt((x - old_x)**2 + (y - old_y)**2)
        self.velocity_history.append(velocity)
        self.timestamps.append(timestamp)

    def add_grasp_force(self, force: float):
        force_with_fluctuation = apply_force_fluctuation(force)
        self.grasp_force_history.append(force_with_fluctuation)

    def check_grasp(self, force: float, is_grasping: bool) -> bool:
        if is_grasping and force > 0.5:
            self.grasp_success = True
            return True
        return False

    def release_at_target(self) -> bool:
        dx = self.current_position[0] - self.target_position[0]
        dy = self.current_position[1] - self.target_position[1]
        self.displacement_error = np.sqrt(dx**2 + dy**2)

        if self.displacement_error < self.object_size * 0.2:
            self.completed = True
            self._calculate_metrics()
            return True
        return False

    def _calculate_metrics(self):
        if self.velocity_history:
            self.shake_rate = float(np.mean(self.velocity_history))
        else:
            self.shake_rate = 0.0

    def calculate_stability(self, f_max: float = 1.0) -> float:
        if not self.grasp_force_history:
            return 0.0
        forces = np.array(self.grasp_force_history)
        integral = np.sum(1 - forces / f_max) / len(forces)
        return max(0.0, min(1.0, integral))

    def get_report(self) -> Dict:
        duration = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        return {
            "module": "move",
            "difficulty": self.difficulty,
            "object_size": self.object_size,
            "completion_time": duration,
            "grasp_success": self.grasp_success,
            "displacement_error": round(self.displacement_error, 3),
            "shake_rate": round(self.shake_rate, 3),
            "completed": self.completed
        }


class CutModule:
    def __init__(self, data_loader, tissue: str = "皮肤", difficulty: int = 1):
        self.data_loader = data_loader
        self.tissue = tissue
        self.difficulty = difficulty
        self.target_path: List[Tuple[float, float]] = []
        self.actual_path: List[Tuple[float, float]] = []
        self.cut_forces: List[float] = []
        self.timestamps: List[float] = []
        self.start_time = None
        self.completed = False
        self.precision_score = 0.0
        self.tear_rate = 0.0

        self._init_params()

    def _init_params(self):
        difficulty_params = {
            1: {"path": "直线", "tissue": "皮肤"},
            2: {"path": "曲线", "tissue": "肌肉"},
            3: {"path": "复杂曲线", "tissue": "肌腱"}
        }
        params = difficulty_params.get(self.difficulty, difficulty_params[1])
        self.path_type = params["path"]
        self.F_tear = 1.5
        self._generate_target_path()

    def _generate_target_path(self):
        if self.path_type == "直线":
            self.target_path = [(i * 0.5, 0.0) for i in range(20)]
        elif self.path_type == "曲线":
            self.target_path = [(i * 0.5, np.sin(i * 0.3) * 0.5) for i in range(20)]
        else:
            self.target_path = [(i * 0.5, np.sin(i * 0.5) * np.cos(i * 0.2) * 0.5) for i in range(20)]

    def start(self):
        self.start_time = datetime.now()
        self.actual_path = []
        self.cut_forces = []
        self.timestamps = []
        self.completed = False

    def add_cut_point(self, x: float, y: float, force: float, timestamp: float):
        self.actual_path.append((x, y))
        force_with_fluctuation = apply_force_fluctuation(force)
        self.cut_forces.append(force_with_fluctuation)
        self.timestamps.append(timestamp)

        if len(self.actual_path) >= len(self.target_path):
            self.completed = True
            self._calculate_metrics()

    def _calculate_metrics(self):
        if not self.actual_path or not self.target_path:
            return

        actual = np.array(self.actual_path)
        target = np.array(self.target_path)

        min_len = min(len(actual), len(target))
        if min_len > 0:
            indices = np.linspace(0, len(target) - 1, min_len).astype(int)
            target_sampled = target[indices]
            deviations = np.linalg.norm(actual[:min_len] - target_sampled, axis=1)
            avg_deviation = np.mean(deviations)
            self.precision_score = max(0.0, 1.0 - avg_deviation / 5.0)
        else:
            self.precision_score = 0.0

        if self.cut_forces:
            forces = np.array(self.cut_forces)
            tear_count = np.sum(forces > self.F_tear)
            self.tear_rate = tear_count / len(forces)
        else:
            self.tear_rate = 0.0

    def calculate_shear_stress(self, force: float, area: float = 0.1) -> float:
        return force / area if area > 0 else 0.0

    def get_force_curve(self) -> Tuple[np.ndarray, np.ndarray]:
        if not self.timestamps or not self.cut_forces:
            return np.array([]), np.array([])
        return np.array(self.timestamps), np.array(self.cut_forces)

    def get_report(self) -> Dict:
        duration = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        return {
            "module": "cut",
            "tissue": self.tissue,
            "difficulty": self.difficulty,
            "path_type": self.path_type,
            "completion_time": duration,
            "precision_score": round(self.precision_score, 3),
            "tear_rate": round(self.tear_rate, 3),
            "path_length": len(self.actual_path),
            "target_length": len(self.target_path),
            "completed": self.completed
        }
