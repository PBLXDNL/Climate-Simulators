import streamlit as st
import plotly.graph_objects as go
import numpy as np

# 1. 页面设置
st.set_page_config(page_title="Slingo (1990) 模拟器", layout="wide")

# 2. 强制纯白背景 CSS
st.markdown("""
    <style>
    .stApp, .main, .block-container { background-color: #FFFFFF !important; color: #000000 !important; }
    [data-testid="stSidebar"] { background-color: #F8F9FA !important; color: #000000 !important; }
    h1, h2, h3, p, span, div { color: #000000 !important; }
    .stAlert { background-color: #F8F9FA !important; border: 1px solid #E0E0E0 !important; color: #000000 !important;}
    </style>
""", unsafe_allow_html=True)

st.title("云层参数对 CO₂ 变暖的补偿效应 (Slingo 1990)")

# --- 侧边栏：参数调节 ---
st.sidebar.header("气候参数调节")
st.sidebar.markdown("---")
# 论文设定：CO2 翻倍产生约 +2.5 W/m² 的辐射强迫
f_co2 = st.sidebar.slider("CO₂ 翻倍辐射强迫 (W/m²)", 2.0, 3.0, 2.5, 0.1)

st.sidebar.subheader("低云反馈调节")
delta_f = st.sidebar.slider("云量增加比例 Δf (%)", 0.0, 10.0, 0.0, 0.5)
delta_lwp = st.sidebar.slider("液态水路径增加 ΔLWP (%)", 0.0, 30.0, 0.0, 1.0)
delta_r = st.sidebar.slider("云滴半径减小 Δr (%)", 0.0, 20.0, 0.0, 1.0)

# --- 核心物理逻辑 ---
# 基于 Slingo 1990 敏感度系数：
# ΔF = (∂F/∂f)Δf + (∂F/∂LWP)ΔLWP + (∂F/∂r)Δr
s_f = 2.5 / 17.0  # 约 17% 的云量增加可抵消 CO2
s_lwp = 2.5 / 27.0  # 约 27% 的 LWP 增加可抵消 CO2
s_r = 2.5 / 17.0  # 约 17% 的半径减小可抵消 CO2

cloud_forcing = -(s_f * delta_f + s_lwp * delta_lwp + s_r * delta_r)
net_forcing = f_co2 + cloud_forcing

# --- 视觉展示：左右分栏 ---
col1, col2 = st.columns([1, 1])

with col1:
    # 动态仪表盘：展示净辐射平衡
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=net_forcing,
        domain={'x': [0, 1], 'y': [0, 1]},
        delta={'reference': f_co2, 'increasing': {'color': "red"}, 'decreasing': {'color': "blue"}},
        title={'text': "全球净辐射变化 (W/m²)", 'font': {'size': 20}},
        gauge={
            'axis': {'range': [-2, 3], 'tickwidth': 1},
            'bar': {'color': "black"},
            'steps': [
                {'range': [-2, -0.1], 'color': "#a6cee3"},  # 冷却
                {'range': [-0.1, 0.1], 'color': "#33a02c"},  # 平衡
                {'range': [0.1, 3], 'color': "#fb9a99"}],  # 变暖
            'threshold': {'line': {'color': "white", 'width': 4}, 'thickness': 0.75, 'value': 0}
        }
    ))
    fig_gauge.update_layout(paper_bgcolor='white', height=400)
    st.plotly_chart(fig_gauge, use_container_width=True)

with col2:
    # 3. 绘制 3D 敏感度曲面 (展示 f 和 r 的权衡)
    f_space = np.linspace(0, 15, 20)
    r_space = np.linspace(0, 25, 20)
    F, R = np.meshgrid(f_space, r_space)
    # 计算在该平面上 offset CO2 所需的 LWP 或 剩余 Force
    Z = f_co2 - (s_f * F + s_r * R)

    fig_3d = go.Figure(data=[go.Surface(z=Z, x=f_space, y=r_space, colorscale='RdBu', reversescale=True)])
    # 添加当前位置点
    fig_3d.add_trace(
        go.Scatter3d(x=[delta_f], y=[delta_r], z=[net_forcing], mode='markers', marker=dict(size=10, color='yellow')))

    fig_3d.update_layout(
        title="云量与半径变化的辐射权衡空间",
        scene=dict(
            xaxis_title='云量 Δf (%)',
            yaxis_title='半径减小 Δr (%)',
            zaxis_title='净强迫 (W/m²)',
            zaxis=dict(range=[-2, 3])
        ),
        margin=dict(l=0, r=0, b=0, t=40), height=400
    )
    st.plotly_chart(fig_3d, use_container_width=True)

# --- 科学诊断反馈 ---
st.markdown("---")
st.markdown(f"**当前环境设定：** CO₂ 翻倍强迫 = {f_co2} W/m²")

if abs(net_forcing) <= 0.1:
    st.success(
        f"**机制诊断：** 辐射达到平衡。当前云量增加 ({delta_f}%)、LWP增加 ({delta_lwp}%) 以及云滴半径减小 ({delta_r}%) 的组合，已成功抵消了温室效应产生的正辐射强迫。这验证了 Slingo 1990 关于低云对气候敏感度调节的重要论述。")
elif net_forcing > 0.1:
    st.error(
        f"**机制诊断：** 全球变暖。当前的云反馈强度不足以完全抵消 CO₂ 产生的 {f_co2} W/m² 强迫。系统存在 {net_forcing:.2f} W/m² 的能量盈余，将导致全球平均气温继续上升。")
else:
    st.info(
        f"**机制诊断：** 全球冷却。由于云层的负辐射强迫 ({-cloud_forcing:.2f} W/m²) 超过了温室效应，地球系统出现能量亏损，表现为过度的冷却补偿。")