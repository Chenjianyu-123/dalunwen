import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from matplotlib import font_manager
from typing import List, Tuple, Dict, Optional
from datetime import datetime
matplotlib.use('Agg')

font_paths = font_manager.findSystemFonts(fontpaths=None, fontext='ttf')
for font_path in font_paths:
    if 'simsun' in font_path.lower() or 'songti' in font_path.lower():
        font_manager.fontManager.addfont(font_path)
        break

chinese_font = 'SimSun'
english_font = 'Times New Roman'

plt.rcParams['font.sans-serif'] = [chinese_font, english_font, 'Arial']
plt.rcParams['font.serif'] = [english_font]
plt.rcParams['axes.unicode_minus'] = False


class CurveGenerator:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        self._ensure_directories()
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    def _ensure_directories(self):
        dirs = ['suture', 'knot', 'move', 'cut']
        for d in dirs:
            path = os.path.join(self.output_dir, d)
            if not os.path.exists(path):
                os.makedirs(path)

    def _get_timestamped_path(self, module: str, base_name: str) -> str:
        filename = f"{base_name}_{self.timestamp}.png"
        return os.path.join(self.output_dir, module, filename)

    def save_puncture_curve(self, data: np.ndarray, tissue: str, save_path: Optional[str] = None) -> str:
        if data.size == 0:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(data[:, 0], data[:, 1], 'b-', linewidth=2, label='穿刺力')
        ax.set_xlabel('深度 (mm)', fontsize=12)
        ax.set_ylabel('力 (N)', fontsize=12)
        ax.set_title(f'{tissue}组织穿刺力-深度曲线', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        if save_path is None:
            save_path = self._get_timestamped_path('suture', f'puncture_{tissue}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_tighten_curve(self, data: np.ndarray, tissue: str, save_path: Optional[str] = None) -> str:
        if data.size == 0:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(data[:, 0], data[:, 1], 'r-', linewidth=2, label='收紧力')
        
        max_force_idx = np.argmax(data[:, 1])
        ax.axvline(x=data[max_force_idx, 0], color='orange', linestyle='--', label=f'屈服点 ({data[max_force_idx, 0]:.2f}mm)')
        
        ax.set_xlabel('位移 (mm)', fontsize=12)
        ax.set_ylabel('力 (N)', fontsize=12)
        ax.set_title(f'{tissue}组织收紧/撕裂力-位移曲线', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        if save_path is None:
            save_path = self._get_timestamped_path('suture', f'tighten_{tissue}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_lead_friction_curve(self, data: np.ndarray, tissue: str, save_path: Optional[str] = None) -> str:
        if data.size == 0:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(data[:, 0], data[:, 1], 'g-', linewidth=2, label='摩擦力')
        ax.set_xlabel('速度 (mm/s)', fontsize=12)
        ax.set_ylabel('力 (N)', fontsize=12)
        ax.set_title(f'{tissue}组织引线摩擦力-速度曲线 (Stribeck)', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        if save_path is None:
            save_path = self._get_timestamped_path('suture', f'lead_friction_{tissue}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_knot_force_curve(self, data: np.ndarray, tissue: str, save_path: Optional[str] = None) -> str:
        if data.size == 0:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(data[:, 0], data[:, 1], 'm-', linewidth=2, label='打结力')
        
        max_force_idx = np.argmax(data[:, 1])
        ax.axvline(x=data[max_force_idx, 0], color='orange', linestyle='--', label=f'最大力 ({data[max_force_idx, 1]:.2f}N)')
        
        ax.set_xlabel('位移 (mm)', fontsize=12)
        ax.set_ylabel('力 (N)', fontsize=12)
        ax.set_title(f'{tissue}组织打结力-位移曲线', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        if save_path is None:
            save_path = self._get_timestamped_path('knot', f'knot_force_{tissue}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_tension_history(self, timestamps: np.ndarray, forces: np.ndarray, 
                            tissue: str, save_path: Optional[str] = None) -> str:
        if timestamps.size == 0 or forces.size == 0:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(timestamps, forces, 'b-', linewidth=2, marker='o', markersize=4, label='张力')
        
        mean_force = np.mean(forces)
        ax.axhline(y=mean_force, color='red', linestyle='--', label=f'平均张力 ({mean_force:.2f}N)')
        
        ax.set_xlabel('时间 (s)', fontsize=12)
        ax.set_ylabel('张力 (N)', fontsize=12)
        ax.set_title(f'{tissue}缝合张力随时间变化曲线', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        if save_path is None:
            save_path = self._get_timestamped_path('suture', f'tension_history_{tissue}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_stitch_distance_bar(self, distances: List[float], tissue: str,
                                 save_path: Optional[str] = None) -> str:
        if not distances:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 6))
        x_positions = range(1, len(distances) + 1)
        bars = ax.bar(x_positions, distances, color='steelblue', alpha=0.7, label='针距')
        
        mean_dist = np.mean(distances)
        ax.axhline(y=mean_dist, color='red', linestyle='--', linewidth=2, label=f'平均针距 ({mean_dist:.2f}mm)')
        
        ax.set_xlabel('针脚序号', fontsize=12)
        ax.set_ylabel('针距 (mm)', fontsize=12)
        ax.set_title(f'{tissue}缝合针距分布', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        ax.legend()
        
        if save_path is None:
            save_path = self._get_timestamped_path('suture', f'stitch_distance_{tissue}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_knot_torque_history(self, timestamps: np.ndarray, torques: np.ndarray,
                                knot_type: str, save_path: Optional[str] = None) -> str:
        if timestamps.size == 0 or torques.size == 0:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(timestamps, torques, 'purple', linewidth=2, marker='s', markersize=4, label='扭矩')
        
        ax.set_xlabel('时间 (s)', fontsize=12)
        ax.set_ylabel('扭矩 (N·m)', fontsize=12)
        ax.set_title(f'{knot_type}打结扭矩随时间变化', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        if save_path is None:
            save_path = self._get_timestamped_path('knot', f'torque_history_{knot_type}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_stability_gauge(self, stability_score: float, knot_type: str,
                            save_path: Optional[str] = None) -> str:
        fig, ax = plt.subplots(figsize=(8, 6), subplot_kw={'projection': 'polar'})
        
        theta = np.linspace(0, np.pi, 100)
        r = np.ones_like(theta)
        colors = plt.cm.RdYlGn(theta / np.pi)
        for i in range(len(theta) - 1):
            ax.fill_between([theta[i], theta[i+1]], [0], [1], color=colors[i], alpha=0.3)
        
        score_angle = np.pi * (1 - stability_score)
        ax.plot([score_angle, score_angle], [0, 1], 'k-', linewidth=3)
        ax.scatter([score_angle], [0.8], color='red', s=100, zorder=5)
        
        ax.set_ylim(0, 1)
        ax.set_yticks([])
        ax.set_xticks([])
        ax.set_title(f'{knot_type}打结稳定性评分\n{stability_score:.2f}', fontsize=14, fontweight='bold', pad=20)
        
        if save_path is None:
            save_path = self._get_timestamped_path('knot', f'stability_{knot_type}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_displacement_error(self, actual_pos: List[Tuple[float, float]], 
                               target_pos: Tuple[float, float],
                               difficulty: int, save_path: Optional[str] = None) -> str:
        if not actual_pos:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        ax.plot(*target_pos, 'go', markersize=15, label='目标位置', markeredgecolor='darkgreen', markeredgewidth=2)
        
        actual_array = np.array(actual_pos)
        ax.plot(actual_array[:, 0], actual_array[:, 1], 'b-', linewidth=1, alpha=0.5, label='移动路径')
        ax.plot(actual_array[:, 0], actual_array[:, 1], 'bo', markersize=4, alpha=0.7)
        
        ax.set_xlabel('X 位置 (mm)', fontsize=12)
        ax.set_ylabel('Y 位置 (mm)', fontsize=12)
        ax.set_title(f'移动微小物体训练 - 难度{difficulty}\n位移误差: {np.linalg.norm(np.array(actual_pos[-1]) - np.array(target_pos)):.3f}mm', 
                    fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        ax.axis('equal')
        
        if save_path is None:
            save_path = self._get_timestamped_path('move', f'displacement_d{difficulty}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_shake_analysis(self, velocities: List[float], timestamps: List[float],
                           difficulty: int, save_path: Optional[str] = None) -> str:
        if not velocities or not timestamps:
            return ""
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        
        ax1.plot(timestamps, velocities, 'b-', linewidth=1, alpha=0.7)
        ax1.axhline(y=np.mean(velocities), color='r', linestyle='--', label=f'平均速度: {np.mean(velocities):.3f}mm/s')
        ax1.set_xlabel('时间 (s)', fontsize=12)
        ax1.set_ylabel('速度 (mm/s)', fontsize=12)
        ax1.set_title(f'难度{difficulty} - 手部抖动速度曲线', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        ax2.hist(velocities, bins=20, color='steelblue', alpha=0.7, edgecolor='black')
        ax2.axvline(x=np.mean(velocities), color='red', linestyle='--', linewidth=2, label=f'均值: {np.mean(velocities):.3f}')
        ax2.set_xlabel('速度 (mm/s)', fontsize=12)
        ax2.set_ylabel('频次', fontsize=12)
        ax2.set_title('抖动速度分布直方图', fontsize=12)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self._get_timestamped_path('move', f'shake_analysis_d{difficulty}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_cut_path_comparison(self, actual_path: List[Tuple[float, float]], 
                                target_path: List[Tuple[float, float]],
                                path_type: str, save_path: Optional[str] = None) -> str:
        if not actual_path or not target_path:
            return ""
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        target_array = np.array(target_path)
        actual_array = np.array(actual_path)
        
        ax.plot(target_array[:, 0], target_array[:, 1], 'g-', linewidth=3, label='目标路径', alpha=0.7)
        ax.plot(actual_array[:, 0], actual_array[:, 1], 'r--', linewidth=2, label='实际路径', marker='o', markersize=3)
        
        ax.set_xlabel('X 位置 (mm)', fontsize=12)
        ax.set_ylabel('Y 位置 (mm)', fontsize=12)
        ax.set_title(f'{path_type}切割路径对比', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        ax.axis('equal')
        
        if save_path is None:
            save_path = self._get_timestamped_path('cut', f'cut_path_{path_type}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_cut_force_curve(self, timestamps: np.ndarray, forces: np.ndarray,
                           path_type: str, save_path: Optional[str] = None) -> str:
        if timestamps.size == 0 or forces.size == 0:
            return ""
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(timestamps, forces, 'orange', linewidth=2, marker='d', markersize=4, label='剪切力')
        
        tear_threshold = 1.5
        ax.axhline(y=tear_threshold, color='red', linestyle='--', linewidth=2, label=f'撕裂阈值 ({tear_threshold}N)')
        
        ax.set_xlabel('时间 (s)', fontsize=12)
        ax.set_ylabel('剪切力 (N)', fontsize=12)
        ax.set_title(f'{path_type}剪切力随时间变化', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        if save_path is None:
            save_path = self._get_timestamped_path('cut', f'cut_force_{path_type}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_precision_tear_chart(self, precision: float, tear_rate: float,
                                 path_type: str, save_path: Optional[str] = None) -> str:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        colors1 = ['#ff6b6b' if precision < 0.7 else '#ffd93d' if precision < 0.9 else '#6bcb77']
        ax1.bar(['切割精度'], [precision], color=colors1[0], edgecolor='black', linewidth=2)
        ax1.set_ylim(0, 1)
        ax1.set_ylabel('评分', fontsize=12)
        ax1.set_title(f'切割精度: {precision:.2%}', fontsize=12)
        ax1.axhline(y=0.8, color='green', linestyle='--', alpha=0.7)
        
        colors2 = ['#ff6b6b' if tear_rate > 0.3 else '#ffd93d' if tear_rate > 0.1 else '#6bcb77']
        ax2.bar(['撕裂率'], [tear_rate], color=colors2[0], edgecolor='black', linewidth=2)
        ax2.set_ylim(0, 1)
        ax2.set_ylabel('撕裂率', fontsize=12)
        ax2.set_title(f'组织撕裂率: {tear_rate:.2%}', fontsize=12)
        ax2.axhline(y=0.3, color='red', linestyle='--', alpha=0.7)
        
        plt.suptitle(f'{path_type}训练结果', fontsize=14, fontweight='bold')
        
        if save_path is None:
            save_path = self._get_timestamped_path('cut', f'result_{path_type}')
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path

    def save_module_summary(self, module_name: str, metrics: Dict, save_path: Optional[str] = None) -> str:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.axis('off')
        
        title_text = f'{module_name}训练报告'
        ax.text(0.5, 0.95, title_text, fontsize=18, fontweight='bold', 
                ha='center', va='top', transform=ax.transAxes)
        
        y_pos = 0.8
        for key, value in metrics.items():
            if isinstance(value, float):
                text = f'{key}: {value:.3f}'
            else:
                text = f'{key}: {value}'
            ax.text(0.1, y_pos, text, fontsize=12, transform=ax.transAxes)
            y_pos -= 0.08
        
        if save_path is None:
            filename = f"{module_name}_summary_{self.timestamp}.png"
            save_path = os.path.join(self.output_dir, filename)
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        return save_path
