import streamlit as st
import plotly.graph_objects as go
import numpy as np

# 1. 页面设置
st.set_page_config(page_title="Albrecht效应模拟器", layout="centered")

# 2. 强制纯白背景 CSS (学术汇报风格)
st.markdown("""
    <style>
    .stApp, .main, .block-container { background-color: #FFFFFF !important; color: #000000 !important; }
    [data-testid="stSidebar"] { background-color: #F8F9FA !important; color: #000000 !important; }
    h1, h2, h3, p, span, div { color: #000000 !important; }
    .stAlert { background-color: #F8F9FA !important; border: 1px solid #E0E0E0 !important; color: #000000 !important;}
    </style>
""", unsafe_allow_html=True)

st.title("气溶胶云寿命效应 (Albrecht 1989)")

# --- 侧边栏：环境参数调节 ---
st.sidebar.header("边界层参数输入")
ccn = st.sidebar.slider("云凝结核浓度 CCN (cm⁻³)", 10, 1000, 50, 10)
wind_speed = st.sidebar.slider("海表风速 (m/s)", 3.0, 12.0, 7.0, 0.5)

# --- 核心物理模型 (基于 Albrecht 1989 一维热力学参数化) ---
# 1. 降水效率：随 CCN 增加而显著下降 (抑制毛毛雨机制)
precip_efficiency = np.exp(-ccn / 150.0)

# 2. 边界层状态：降水带走水分导致环境相对湿度(RH)和云内总水混合比饱和度(SR)下降
# 参考论文 Fig.4 的敏感度趋势
base_SR = 1.15 + (wind_speed - 7.0) * 0.01  # 风速调节海表蒸发
base_RH = 0.90 + (wind_speed - 7.0) * 0.005

current_SR = base_SR - (0.12 * precip_efficiency)
current_RH = base_RH - (0.08 * precip_efficiency)

# 3. 计算云量 (Fractional Cloudiness)
# 公式来源：FC = (SR - 1) / (SR - RH) [cite: 362]
if current_SR <= 1.0:
    fc = 0.0
else:
    fc = (current_SR - 1.0) / (current_SR - current_RH)
    fc = min(1.0, max(0.0, fc))

# --- 绘制对比柱状图 ---
fig = go.Figure()

# 降水流失效率柱 (红色系)
fig.add_trace(go.Bar(
    x=['毛毛雨流失效率'],
    y=[precip_efficiency * 100],
    marker_color='#fb9a99',
    name='降水消耗',
    text=[f"{precip_efficiency*100:.1f}%"],
    textposition='auto'
))

# 云覆盖率柱 (蓝色系)
fig.add_trace(go.Bar(
    x=['低云覆盖率 (FC)'],
    y=[fc * 100],
    marker_color='#a6cee3',
    name='云量保持',
    text=[f"{fc*100:.1f}%"],
    textposition='auto'
))

fig.update_layout(
    title="气溶胶对降水抑制与云量演化的影响",
    yaxis_title="百分比 (%)",
    yaxis=dict(range=[0, 100]),
    plot_bgcolor='#FFFFFF',
    paper_bgcolor='#FFFFFF',
    font=dict(color='black'),
    showlegend=False
)
fig.update_xaxes(showline=True, linewidth=1, linecolor='black')
fig.update_yaxes(showline=True, linewidth=1, linecolor='black', gridcolor='#EEEEEE')

st.plotly_chart(fig, use_container_width=True)

# --- 科学文本诊断反馈 ---
st.markdown("---")
st.markdown(f"**当前云层物理厚度相关状态：** 海洋低层层积云/碎积云")
st.markdown(f"**微物理与边界层状态：** CCN = {ccn} cm⁻³ | 降水率 $\\approx$ {precip_efficiency*1.0:.2f} mm/day")

# 机制诊断逻辑
if precip_efficiency > 0.4:
    st.error("**机制诊断：** 当前处于洁净海洋大气环境。由于云凝结核 (CCN) 浓度较低，云滴有效半径较大，通过碰撞-并合过程高效产生毛毛雨 (Drizzle)。降水不仅直接消耗云内液态水路径，还通过云下层蒸发冷却稳定了边界层，导致云层破裂。此状态下云覆盖率显著降低。")
else:
    st.success("**机制诊断：** 当前处于气溶胶污染环境。高浓度 CCN 显著抑制了降水过程，毛毛雨效率大幅下降。由于液态水无法通过降水移除，水分在云层中长期留存，导致云寿命延长及云量 (Fractional Cloudiness) 增加。这种机制产生的反射增强是对 Twomey 效应的重要补充。")