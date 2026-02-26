# 版本说明

---

## v1.0 (初始版本)
手术技能基础训练模拟系统 - 初始版本

### 功能特性
- 四个训练模块：缝合、打结、移动微小物体、剪切
- CSV数据加载与插值计算
- 数据曲线可视化生成
- Streamlit Web交互界面

### 运行方式
```bash
streamlit run app.py
```

---

## v1.1 (1%力波动)
在v1.0基础上添加：

### 新增功能
- **力波动模拟**: 在所有力计算中添加±1%的固定波动

### 修改详情 (src/training_modules.py)
```python
FORCE_FLUCTUATION = 0.01

def apply_force_fluctuation(force: float) -> float:
    return force * (1 + np.random.uniform(-FORCE_FLUCTUATION, FORCE_FLUCTUATION))
```

---

## v1.2 (当前版本 - 1%-10%随机力波动)

在v1.1基础上修改：

### 新增功能
- **随机力波动**: 每次力计算时随机选择1%-10%之间的波动幅度

### 修改详情 (src/training_modules.py)
```python
FORCE_FLUCTUATION_MIN = 0.01  # 1%
FORCE_FLUCTUATION_MAX = 0.10  # 10%

def apply_force_fluctuation(force: float) -> float:
    fluctuation = np.random.uniform(FORCE_FLUCTUATION_MIN, FORCE_FLUCTUATION_MAX)
    return force * (1 + np.random.uniform(-fluctuation, fluctuation))
```

### 应用到的模块:
| 模块 | 方法 | 波动范围 |
|------|------|----------|
| 缝合模块 | add_stitch() | 1%-10% 随机 |
| 打结模块 | add_rotation() | 1%-10% 随机 |
| 移动物体模块 | add_grasp_force() | 1%-10% 随机 |
| 剪切模块 | add_cut_point() | 1%-10% 随机 |

---

## 版本对比

| 功能 | v1.0 | v1.1 | v1.2 |
|------|------|------|------|
| 四个训练模块 | ✅ | ✅ | ✅ |
| CSV数据加载 | ✅ | ✅ | ✅ |
| 曲线生成 | ✅ | ✅ | ✅ |
| Web界面 | ✅ | ✅ | ✅ |
| 字体设置 | ✅ | ✅ | ✅ |
| 图像时间戳 | ✅ | ✅ | ✅ |
| 力波动模拟 | ❌ | ±1% | 1%-10%随机 |

---

## 运行方式
```bash
streamlit run app.py
```

访问 http://localhost:8501 ，在侧边栏选择版本即可切换。
