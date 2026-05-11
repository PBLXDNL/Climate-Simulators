import streamlit as st
import plotly.graph_objects as go
import numpy as np

# 1. 设置页面
st.set_page_config(page_title="Twomey效应", layout="centered")

# 2. 强制纯白背景 CSS
st.markdown("""
    <style>
    .stApp, .main, .block-container { background-color: #FFFFFF !important; color: #000000 !important; }
    [data-testid="stSidebar"] { background-color: #F8F9FA !important; color: #000000 !important; }
    h1, h2, h3, p, span, div { color: #000000 !important; }
    /* 弱化提示框的默认鲜艳底色，使其更具学术感 */
    .stAlert { background-color: #F8F9FA !important; border: 1px solid #E0E0E0 !important; color: #000000 !important;}
    </style>
""", unsafe_allow_html=True)

st.title("气溶胶反照率效应 (Twomey 1977)")

# --- 侧边栏参数 ---
st.sidebar.header("微物理参数输入")
N_current = st.sidebar.slider("云凝结核浓度 N (cm⁻³)", 25, 3000, 25, 25)
cloud_type = st.sidebar.selectbox("初始云层物理厚度", ["薄云 (250米)", "中等云 (1公里)", "厚云 (4公里)"])
abs_type = st.sidebar.selectbox("气溶胶吸收特性", ["无吸收", "中度吸收", "重度吸收"])

# --- 物理参数映射 ---
cloud_params = {
    "薄云 (250米)": {"T0": 8.44, "h": 0.25},
    "中等云 (1公里)": {"T0": 33.8, "h": 1.0},
    "厚云 (4公里)": {"T0": 270.0, "h": 4.0}
}
abs_dict = {"无吸收": 0.0, "中度吸收": 0.01, "重度吸收": 0.1}

T0 = cloud_params[cloud_type]["T0"]
h = cloud_params[cloud_type]["h"]
abs_base = abs_dict[abs_type]

# --- 核心计算 (双流近似) ---
def calc_albedo(N_val, T0, h, abs_base):
    g = 0.85
    tau = T0 * (N_val / 25.0)**(1/3)
    tau_a = abs_base * (N_val / 1000.0) * h
    tau_a = np.maximum(tau_a, 1e-9)
    tau_star = (1 - g) * tau
    s = np.sqrt(tau_a / tau_star)
    R_inf = (1 - s) / (1 + s)
    exp_term = np.exp(-2 * s * tau_star)
    albedo = R_inf * (1 - exp_term) / (1 - R_inf**2 * exp_term)
    return albedo, tau, tau_a

# 计算数据
N_axis = np.linspace(25, 3000, 300)
albedo_axis = [calc_albedo(np.array([n]), T0, h, abs_base)[0][0] for n in N_axis]
albedo_axis = np.array(albedo_axis)

current_alb, current_tau, current_tau_a = calc_albedo(np.array([N_current]), T0, h, abs_base)
current_alb = current_alb[0]
current_tau = current_tau[0]
current_tau_a = current_tau_a[0]

# --- 绘图 ---
fig = go.Figure()
fig.add_trace(go.Scatter(x=N_axis, y=albedo_axis*100, mode='lines', name='反照率轨迹', line=dict(color='#1f77b4', width=4)))
fig.add_trace(go.Scatter(x=[N_current], y=[current_alb*100], mode='markers', name='当前状态', marker=dict(color='red', size=12, line=dict(color='black', width=1))))

fig.update_layout(
    xaxis_title="云凝结核浓度 (cm⁻³)",
    yaxis_title="球面反照率 (%)",
    yaxis=dict(range=[0, 100]),
    plot_bgcolor='#FFFFFF',
    paper_bgcolor='#FFFFFF',
    font=dict(color='black'),
    margin=dict(l=40, r=40, t=40, b=10)
)
fig.update_xaxes(showline=True, linewidth=1, linecolor='black', gridcolor='#EEEEEE')
fig.update_yaxes(showline=True, linewidth=1, linecolor='black', gridcolor='#EEEEEE')

st.plotly_chart(fig, use_container_width=True)

# --- 科学文本诊断反馈 ---
st.markdown("---")

# 状态参数展示
st.markdown(f"**当前云层物理厚度：** {cloud_type}")
st.markdown(f"**气溶胶吸收特性：** {abs_type}")
st.markdown(f"**微物理与光学状态：** 浓度 $N = {N_current} \\text{{ cm}}^{{-3}}$ | 光学厚度 $\\tau \\approx {current_tau:.1f}$ | 吸收光学厚度 $\\tau_a \\approx {current_tau_a:.4f}$")

# 机制诊断逻辑
if abs_base == 0:
    st.info("**机制诊断：** 当前气溶胶表现为纯散射特性。随着云凝结核浓度 ($N$) 增加，云滴有效半径减小，导致云层光学厚度 ($\\tau$) 随 $N^{1/3}$ 增加。在缺乏吸收损耗的条件下，短波反射率单调递增，此过程表现为典型的气溶胶第一间接效应（Twomey效应），对地表-大气系统产生**负辐射强迫（冷却效应）**。")
elif cloud_type == "厚云 (4公里)" and N_current > 300:
    st.error("**机制诊断：** 当前云层处于光学深厚状态。在强吸收性气溶胶的介入下，尽管云滴浓度增加提升了总光学厚度 ($\\tau$)，但在频繁的多重散射过程中，光子逃逸云层的概率大幅降低。吸收光学厚度 ($\\tau_a$) 的作用被非线性放大并压倒了增亮效应。此状态下，气溶胶浓度的上升导致球面反照率下降，产生**正辐射强迫（变暖效应）**。")
else:
    st.success("**机制诊断：** 尽管存在吸收性气溶胶，但由于当前云层物理厚度有限，光子在云内的平均散射自由程较短，被气溶胶捕获吸收的概率相对较低。因此，云滴增多带来的散射增强作用（增亮效应）克服了吸收损耗，云层整体表现为反照率上升及**负辐射强迫（冷却效应）**。")