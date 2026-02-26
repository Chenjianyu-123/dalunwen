import streamlit as st
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from datetime import datetime
import json
import base64
from src.data_loader import CSVDataLoader
from src.training_modules import SutureModule, KnotModule, MoveObjectModule, CutModule, set_fluctuation_enabled
from src.curve_generator import CurveGenerator


st.set_page_config(
    page_title="手术技能基础训练模拟系统",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


CSS_STYLE = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Times+New+Roman&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Times New Roman', 'SimSun', serif !important;
    }
    
    .main-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }
    .module-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        border-left: 4px solid #2a5298;
        transition: transform 0.2s;
    }
    .module-card:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .metric-card {
        background: white;
        border-radius: 8px;
        padding: 15px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #1e3c72;
    }
    .metric-label {
        font-size: 12px;
        color: #666;
    }
    .stButton>button {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        border: none;
        border-radius: 5px;
        padding: 10px 20px;
    }
    .sidebar .stSelectbox {
        margin-bottom: 15px;
    }
    .report-section {
        background: #f0f2f6;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
    div[data-testid="stMetric"] {
        background: #f8f9fa;
        padding: 10px;
        border-radius: 5px;
    }
</style>
"""
st.markdown(CSS_STYLE, unsafe_allow_html=True)


class TrainingSystem:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), "")
        self.output_dir = os.path.join(os.path.dirname(__file__), "output")
        self.curves_dir = os.path.join(self.output_dir, "curves")
        
        if 'data_loader' not in st.session_state:
            st.session_state.data_loader = CSVDataLoader(self.data_dir)
        if 'curve_generator' not in st.session_state:
            st.session_state.curve_generator = CurveGenerator(self.curves_dir)
        if 'current_module' not in st.session_state:
            st.session_state.current_module = None
        if 'training_history' not in st.session_state:
            st.session_state.training_history = []

    def render_header(self):
        st.markdown("""
        <div class="main-header">
            <h1>🏥 手术技能基础训练模拟系统</h1>
            <p>Surgical Skills Basic Training Simulation System</p>
        </div>
        """, unsafe_allow_html=True)

    def render_sidebar(self):
        with st.sidebar:
            st.header("⚙️ 系统设置")
            
            st.subheader("版本选择")
            version = st.selectbox(
                "选择版本",
                ["v1.0 (无波动)", "v1.1 (1%力波动)", "v1.2 (1%-10%随机波动)"],
                index=2
            )
            enable_fluctuation = "v1.1" in version or "v1.2" in version
            
            set_fluctuation_enabled(enable_fluctuation)
            
            if 'enable_fluctuation' not in st.session_state:
                st.session_state.enable_fluctuation = enable_fluctuation
            else:
                if st.session_state.enable_fluctuation != enable_fluctuation:
                    st.session_state.enable_fluctuation = enable_fluctuation
                    st.rerun()
            
            st.subheader("训练模块选择")
            module_choice = st.selectbox(
                "选择训练模块",
                ["缝合训练", "打结训练", "移动微小物体", "剪切训练"],
                index=0
            )
            
            st.subheader("参数设置")
            
            if module_choice == "缝合训练":
                tissue = st.selectbox("组织类型", ["皮肤", "肌肉", "肌腱"])
                difficulty = st.slider("难度等级", 1, 3, 1)
                return "suture", {"tissue": tissue, "difficulty": difficulty}
            
            elif module_choice == "打结训练":
                tissue = st.selectbox("组织类型", ["皮肤", "肌肉", "肌腱"])
                difficulty = st.slider("难度等级", 1, 3, 1)
                return "knot", {"tissue": tissue, "difficulty": difficulty}
            
            elif module_choice == "移动微小物体":
                difficulty = st.slider("难度等级", 1, 3, 1)
                return "move", {"difficulty": difficulty}
            
            elif module_choice == "剪切训练":
                tissue = st.selectbox("组织类型", ["皮肤", "肌肉", "肌腱"])
                difficulty = st.slider("难度等级", 1, 3, 1)
                return "cut", {"tissue": tissue, "difficulty": difficulty}
        
        return None, {}

    def render_module_selection(self):
        st.markdown("### 📋 选择训练模块")
        
        col1, col2, col3, col4 = st.columns(4)
        
        modules = [
            ("🏥", "缝合训练", "练习针线缝合技巧", "suture"),
            ("🔗", "打结训练", "学习各种手术打结", "knot"),
            ("✋", "移动微小物体", "精细夹取训练", "move"),
            ("✂️", "剪切训练", "组织切割技巧", "cut")
        ]
        
        cols = [col1, col2, col3, col4]
        for col, (icon, title, desc, key) in zip(cols, modules):
            with col:
                st.markdown(f"""
                <div class="module-card" style="text-align: center; cursor: pointer;">
                    <h2>{icon}</h2>
                    <h4>{title}</h4>
                    <p>{desc}</p>
                </div>
                """, unsafe_allow_html=True)

    def render_suture_training(self, params):
        st.markdown("### 🏥 缝合训练模块")
        
        tissue = params["tissue"]
        difficulty = params["difficulty"]
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### 实时训练场景")
            
            scene_placeholder = st.empty()
            with scene_placeholder.container():
                st.info("📍 模拟3D训练场景 - 缝合训练")
                st.markdown(f"""
                **当前配置:**
                - 组织类型: {tissue}
                - 难度等级: {difficulty}
                - 目标针脚数: {[3, 5, 7][difficulty-1]}
                
                **操作提示:**
                - 控制针的位置进行穿刺
                - 保持均匀的针距
                - 避免过度拉扯组织
                """)
            
            if st.button("🚀 开始缝合训练", type="primary"):
                module = SutureModule(st.session_state.data_loader, tissue, difficulty)
                module.start()
                
                np.random.seed(datetime.now().second)
                for i in range(module.target_stitches):
                    distance = np.random.uniform(2, 4)
                    force = st.session_state.data_loader.get_puncture_force(tissue, distance * 0.5)
                    force = min(force + np.random.normal(0, 0.1), module.F_max * 1.2)
                    timestamp = i * 2.0
                    module.add_stitch(distance, force, timestamp)
                
                report = module.get_report()
                st.session_state.current_module = module
                st.session_state.training_history.append(report)
                
                st.success(f"训练完成! 均匀性: {report['uniformity_score']:.2%}, 损伤率: {report['damage_rate']:.2%}")
                st.rerun()
        
        with col2:
            st.markdown("#### 实时指标")
            
            if st.session_state.current_module and st.session_state.current_module.__class__.__name__ == "SutureModule":
                module = st.session_state.current_module
                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    st.metric("完成针数", f"{len(module.stitch_distances)}/{module.target_stitches}")
                with col_m2:
                    st.metric("均匀性", f"{module.uniformity_score:.1%}")
                
                st.metric("损伤率", f"{module.damage_rate:.1%}")
                
                if module.stitch_distances:
                    chart_data = {
                        "针脚": list(range(1, len(module.stitch_distances) + 1)),
                        "针距": module.stitch_distances
                    }
                    st.bar_chart(chart_data, x="针脚", y="针距")

    def render_knot_training(self, params):
        st.markdown("### 🔗 打结训练模块")
        
        tissue = params["tissue"]
        difficulty = params["difficulty"]
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### 实时训练场景")
            
            knot_types = {1: "单结", 2: "双结", 3: "外科结"}
            target_angles = {1: 360, 2: 720, 3: 1080}
            
            st.info(f"📍 模拟3D训练场景 - 打结训练")
            st.markdown(f"""
            **当前配置:**
            - 组织类型: {tissue}
            - 难度等级: {difficulty}
            - 打结类型: {knot_types[difficulty]}
            - 目标扭转角度: {target_angles[difficulty]}°
            
            **操作提示:**
            - 旋转器械完成扭转
            - 保持稳定的张力
            - 避免张力波动过大
            """)
            
            if st.button("🚀 开始打结训练", type="primary"):
                module = KnotModule(st.session_state.data_loader, tissue, difficulty)
                module.start()
                
                np.random.seed(datetime.now().second)
                angle_per_step = target_angles[difficulty] / 10
                for i in range(10):
                    angle_delta = angle_per_step
                    torque = module.calculate_torque(1000, 1000, 500, 0.5)
                    torque = torque * np.random.uniform(0.7, 1.3)
                    timestamp = i * 1.5
                    module.add_rotation(angle_delta, torque, timestamp)
                
                report = module.get_report()
                st.session_state.current_module = module
                st.session_state.training_history.append(report)
                
                st.success(f"训练完成! 稳定性: {report['stability_score']:.2%}, 张力波动: {report['tension_fluctuation']:.4f}")
                st.rerun()
        
        with col2:
            st.markdown("#### 实时指标")
            
            if st.session_state.current_module and st.session_state.current_module.__class__.__name__ == "KnotModule":
                module = st.session_state.current_module
                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    st.metric("当前角度", f"{module.cumulative_angle:.0f}°")
                with col_m2:
                    st.metric("目标角度", f"{module.target_angle}°")
                
                st.metric("稳定性", f"{module.stability_score:.1%}")

    def render_move_training(self, params):
        st.markdown("### ✋ 移动微小物体训练模块")
        
        difficulty = params["difficulty"]
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### 实时训练场景")
            
            object_sizes = {1: "1.2-1.5mm", 2: "0.8-1.2mm", 3: "0.5-0.8mm"}
            target_areas = {1: "5mm", 2: "4mm", 3: "3mm"}
            
            st.info(f"📍 模拟3D训练场景 - 移动微小物体")
            st.markdown(f"""
            **当前配置:**
            - 难度等级: {difficulty}
            - 物体尺寸: {object_sizes[difficulty]}
            - 目标区域: {target_areas[difficulty]}
            
            **操作提示:**
            - 使用镊子夹取微小物体
            - 保持稳定，避免抖动
            - 精确放置到目标区域
            """)
            
            if st.button("🚀 开始移动训练", type="primary"):
                module = MoveObjectModule(st.session_state.data_loader, difficulty)
                module.start()
                
                np.random.seed(datetime.now().second)
                target_x, target_y = module.target_position
                
                for i in range(20):
                    x = target_x + np.random.normal(0, 0.5)
                    y = target_y + np.random.normal(0, 0.5)
                    timestamp = i * 0.5
                    module.update_position(x, y, timestamp)
                    
                    force = np.random.uniform(0.3, 0.8)
                    module.add_grasp_force(force)
                
                module.current_position = (target_x + np.random.uniform(-0.2, 0.2), 
                                         target_y + np.random.uniform(-0.2, 0.2))
                module.release_at_target()
                
                report = module.get_report()
                st.session_state.current_module = module
                st.session_state.training_history.append(report)
                
                st.success(f"训练完成! 位移误差: {report['displacement_error']:.3f}mm, 抖动率: {report['shake_rate']:.3f}")
                st.rerun()
        
        with col2:
            st.markdown("#### 实时指标")
            
            if st.session_state.current_module and st.session_state.current_module.__class__.__name__ == "MoveObjectModule":
                module = st.session_state.current_module
                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    st.metric("夹取状态", "成功" if module.grasp_success else "未完成")
                with col_m2:
                    st.metric("位移误差", f"{module.displacement_error:.3f}mm")
                
                st.metric("抖动率", f"{module.shake_rate:.3f}")

    def render_cut_training(self, params):
        st.markdown("### ✂️ 剪切训练模块")
        
        tissue = params["tissue"]
        difficulty = params["difficulty"]
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### 实时训练场景")
            
            path_types = {1: "直线", 2: "曲线", 3: "复杂曲线"}
            
            st.info(f"📍 模拟3D训练场景 - 剪切训练")
            st.markdown(f"""
            **当前配置:**
            - 组织类型: {tissue}
            - 难度等级: {difficulty}
            - 切割路径: {path_types[difficulty]}
            
            **操作提示:**
            - 沿目标路径切割组织
            - 保持稳定的剪切力
            - 避免组织撕裂
            """)
            
            if st.button("🚀 开始剪切训练", type="primary"):
                module = CutModule(st.session_state.data_loader, tissue, difficulty)
                module.start()
                
                np.random.seed(datetime.now().second)
                for i in range(len(module.target_path)):
                    x, y = module.target_path[i]
                    x += np.random.normal(0, 0.3)
                    y += np.random.normal(0, 0.3)
                    force = np.random.uniform(0.5, 1.5)
                    timestamp = i * 0.8
                    module.add_cut_point(x, y, force, timestamp)
                
                report = module.get_report()
                st.session_state.current_module = module
                st.session_state.training_history.append(report)
                
                st.success(f"训练完成! 切割精度: {report['precision_score']:.2%}, 撕裂率: {report['tear_rate']:.2%}")
                st.rerun()
        
        with col2:
            st.markdown("#### 实时指标")
            
            if st.session_state.current_module and st.session_state.current_module.__class__.__name__ == "CutModule":
                module = st.session_state.current_module
                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    st.metric("切割精度", f"{module.precision_score:.1%}")
                with col_m2:
                    st.metric("撕裂率", f"{module.tear_rate:.1%}")
                
                st.metric("完成进度", f"{len(module.actual_path)}/{len(module.target_path)}")

    def render_curves_section(self):
        st.markdown("---")
        st.markdown("### 📊 数据曲线展示")
        
        tab1, tab2, tab3, tab4 = st.tabs(["缝合模块曲线", "打结模块曲线", "移动模块曲线", "剪切模块曲线"])
        
        data_loader = st.session_state.data_loader
        curve_gen = st.session_state.curve_generator
        
        with tab1:
            st.markdown("#### 缝合训练 - 穿刺力曲线")
            
            tissue_type = st.selectbox("选择组织", ["皮肤", "肌肉", "肌腱"], key="puncture_tissue")
            
            puncture_data = data_loader.get_puncture_data(tissue_type)
            if puncture_data.size > 0:
                path = curve_gen.save_puncture_curve(puncture_data, tissue_type)
                if path and os.path.exists(path):
                    st.image(path, caption=f"{tissue_type}穿刺力-深度曲线")
            
            tighten_data = data_loader.get_tighten_data(tissue_type)
            if tighten_data.size > 0:
                path = curve_gen.save_tighten_curve(tighten_data, tissue_type)
                if path and os.path.exists(path):
                    st.image(path, caption=f"{tissue_type}收紧/撕裂力-位移曲线")
            
            lead_data = data_loader.get_lead_data(tissue_type)
            if lead_data.size > 0:
                path = curve_gen.save_lead_friction_curve(lead_data, tissue_type)
                if path and os.path.exists(path):
                    st.image(path, caption=f"{tissue_type}摩擦力-速度曲线")
        
        with tab2:
            st.markdown("#### 打结训练 - 力曲线")
            
            tissue_type = st.selectbox("选择组织", ["皮肤", "肌肉", "肌腱"], key="knot_tissue")
            
            knot_data = data_loader.get_knot_data(tissue_type)
            if knot_data.size > 0:
                path = curve_gen.save_knot_force_curve(knot_data, tissue_type)
                if path and os.path.exists(path):
                    st.image(path, caption=f"{tissue_type}打结力-位移曲线")
        
        with tab3:
            st.markdown("#### 移动物体 - 误差分析")
            
            difficulty = st.slider("难度等级", 1, 3, 1, key="move_difficulty")
            
            if st.button("生成模拟曲线", key="gen_move_curves"):
                module = MoveObjectModule(data_loader, difficulty)
                module.start()
                
                np.random.seed(42)
                for i in range(50):
                    x = i * 0.2 + np.random.normal(0, 0.1)
                    y = np.sin(i * 0.1) * 0.5 + np.random.normal(0, 0.1)
                    module.update_position(x, y, i * 0.1)
                
                path = curve_gen.save_displacement_error(
                    [(x, y) for x, y in zip(module.velocity_history[:30], 
                                            np.zeros(30))],
                    module.target_position, difficulty
                )
                if os.path.exists(path):
                    st.image(path)
        
        with tab4:
            st.markdown("#### 剪切训练 - 切割分析")
            
            path_type = st.selectbox("路径类型", ["直线", "曲线", "复杂曲线"], key="cut_path")
            
            if st.button("生成模拟曲线", key="gen_cut_curves"):
                module = CutModule(data_loader, "皮肤", 1)
                module.start()
                
                np.random.seed(42)
                for i in range(20):
                    x = i * 0.5
                    y = 0 if path_type == "直线" else np.sin(i * 0.3) * 0.5
                    force = np.random.uniform(0.5, 1.5)
                    module.add_cut_point(x, y, force, i * 0.5)
                
                path = curve_gen.save_cut_path_comparison(
                    module.actual_path, module.target_path, path_type
                )
                if os.path.exists(path):
                    st.image(path)

    def render_history(self):
        st.markdown("---")
        st.markdown("### 📋 训练历史")
        
        if st.session_state.training_history:
            for i, report in enumerate(st.session_state.training_history):
                with st.expander(f"训练记录 {i+1}: {report['module']} - {datetime.now().strftime('%H:%M:%S')}"):
                    st.json(report)
            
            if st.button("清空历史记录"):
                st.session_state.training_history = []
                st.rerun()
        else:
            st.info("暂无训练记录")

    def render_reports(self):
        st.markdown("### 📑 训练报告")
        
        if st.session_state.training_history:
            reports_dir = os.path.join(self.output_dir, "reports")
            if not os.path.exists(reports_dir):
                os.makedirs(reports_dir)
            
            for report in st.session_state.training_history:
                filename = f"{report['module']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                filepath = os.path.join(reports_dir, filename)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(report, f, ensure_ascii=False, indent=2)
            
            st.success(f"报告已保存至 {reports_dir}")
        else:
            st.info("请先完成训练后再生成报告")

    def run(self):
        self.render_header()
        
        module_key, params = self.render_sidebar()
        
        if module_key == "suture":
            self.render_suture_training(params)
        elif module_key == "knot":
            self.render_knot_training(params)
        elif module_key == "move":
            self.render_move_training(params)
        elif module_key == "cut":
            self.render_cut_training(params)
        else:
            self.render_module_selection()
        
        self.render_curves_section()
        
        if st.session_state.training_history:
            self.render_history()
            self.render_reports()


if __name__ == "__main__":
    system = TrainingSystem()
    system.run()
