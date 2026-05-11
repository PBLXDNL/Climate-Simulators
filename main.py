import streamlit as st
import importlib

# 页面配置
st.set_page_config(page_title="气溶胶-云相互作用模拟器", layout="wide")

# 侧边栏导航
st.sidebar.title("论文模拟器选择")
selection = st.sidebar.radio(
    "选择要演示的效应：",
    ["Twomey (1977) - 第一间接效应", 
     "Albrecht (1989) - 云寿命效应", 
     "Slingo (1990) - 气候敏感度"]
)

st.sidebar.markdown("---")
st.sidebar.info("提示：请确保对应脚本（带_app后缀）已上传至 GitHub 仓库。")

# 根据你的最新文件名逻辑进行匹配
if selection == "Twomey (1977) - 第一间接效应":
    # 对应你的 1_Twomey_app.py
    module = importlib.import_module("twomey_app")
elif selection == "Albrecht (1989) - 云寿命效应":
    # 对应你的 2_Albrecht_app.py
    module = importlib.import_module("albrecht_app")
else:
    # 对应你的 3_Slingo_app.py
    module = importlib.import_module("cloud_app")
