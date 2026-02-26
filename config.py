# 项目配置
PROJECT_NAME = "SurgicalSkillsTraining"
VERSION = "1.0.0"

# 目录配置
DATA_DIR = "data"
OUTPUT_DIR = "output"
CURVES_DIR = "output/curves"
REPORTS_DIR = "output/reports"
CONFIG_DIR = "config"

# CSV数据文件
CSV_FILES = {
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

# 训练模块配置
MODULES = {
    "suture": {
        "name": "缝合训练",
        "difficulty_levels": 3,
        "tissue_types": ["皮肤", "肌肉", "肌腱"]
    },
    "knot": {
        "name": "打结训练",
        "difficulty_levels": 3,
        "knot_types": ["单结", "双结", "外科结"]
    },
    "move": {
        "name": "移动微小物体",
        "difficulty_levels": 3,
        "object_sizes": [1.5, 1.0, 0.6]
    },
    "cut": {
        "name": "剪切训练",
        "difficulty_levels": 3,
        "path_types": ["直线", "曲线", "复杂曲线"]
    }
}

# 物理引擎参数
PHYSICS_PARAMS = {
    "xpbd": {
        "stiffness": 1000.0,
        "damping": 0.1,
        "iterations": 10
    },
    "hgo": {
        "skin": {"k1": 0.58, "k2": 0.46, "theta": 0.17, "beta": 0.56},
        "muscle": {"k1": 0.22, "k2": 0.18, "theta": 0.25, "beta": 0.42},
        "tendon": {"k1": 1.15, "k2": 0.92, "theta": 0.12, "beta": 0.68}
    }
}

# 难度等级参数
DIFFICULTY_PARAMS = {
    "suture": {
        1: {"stitches": 3, "tissue": "皮肤", "path": "直线"},
        2: {"stitches": 5, "tissue": "肌肉", "path": "曲线"},
        3: {"stitches": 7, "tissue": "肌腱", "path": "复杂曲线"}
    },
    "knot": {
        1: {"type": "单结", "angle": 360, "time_limit": 60},
        2: {"type": "双结", "angle": 720, "time_limit": 90},
        3: {"type": "外科结", "angle": 1080, "time_limit": 120}
    },
    "move": {
        1: {"size": 1.5, "target": 5.0},
        2: {"size": 1.0, "target": 4.0},
        3: {"size": 0.6, "target": 3.0}
    },
    "cut": {
        1: {"path": "直线", "tissue": "皮肤"},
        2: {"path": "曲线", "tissue": "肌肉"},
        3: {"path": "复杂曲线", "tissue": "肌腱"}
    }
}

# 反馈阈值
FEEDBACK_THRESHOLDS = {
    "uniformity": 0.8,
    "damage_rate": 0.3,
    "stability": 0.15,
    "displacement_error_rate": 0.2,
    "tear_rate": 0.3
}
