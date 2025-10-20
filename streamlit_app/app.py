"""
OrionX - 反洗钱合规管理系统 - Streamlit主应用
OrionX - AML Compliance Management System - Main Streamlit Application
"""

import streamlit as st
from pathlib import Path
import sys
import yaml
import time
import requests

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))


def load_config():
    """加载配置文件"""
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    return {}


def get_value(key: str, default=None):
    """从配置中获取值"""
    config = load_config()
    keys = key.split('.')
    value = config
    try:
        for k in keys:
            value = value[k]
        return value
    except (KeyError, TypeError):
        return default


# ==================== 页面配置 ====================
st.set_page_config(
    page_title='OrionX - 反洗钱合规管理系统',
    page_icon='🛡️',
    layout='wide',
    initial_sidebar_state="expanded"
)


# ==================== 后端就绪探针 ====================
try:
    from streamlit_app.utils.api_client import api_client
except Exception:
    api_client = None

def wait_backend_ready(max_attempts: int = 5, interval_seconds: float = 1.0) -> bool:
    """等待后端健康检查通过
    
    Args:
        max_attempts: 最大重试次数
        interval_seconds: 重试间隔秒数
    
    Returns:
        bool: 是否就绪
    """
    if api_client is None:
        return False
    base_url = getattr(api_client, 'base_url', 'http://localhost:8000/api/v1').rstrip('/')
    health_url = f"{base_url}/health"
    # 回退地址（避免 localhost 解析异常）
    fallback_url = health_url.replace('://localhost:', '://127.0.0.1:')
    for _ in range(max_attempts):
        try:
            r = requests.get(health_url, timeout=2, proxies={"http": None, "https": None})
            if r.ok:
                j = r.json()
                if isinstance(j, dict) and j.get('status') in ('success', 'healthy'):
                    return True
        except Exception:
            # 尝试回退到 127.0.0.1
            try:
                r2 = requests.get(fallback_url, timeout=2, proxies={"http": None, "https": None})
                if r2.ok:
                    j2 = r2.json()
                    if isinstance(j2, dict) and j2.get('status') in ('success', 'healthy'):
                        return True
            except Exception:
                pass
        time.sleep(interval_seconds)
    return False

with st.spinner('🔄 正在检查后端服务健康状态...'):
    backend_ready = wait_backend_ready()
if not backend_ready:
    try:
        base_url = getattr(api_client, 'base_url', 'http://localhost:8000/api/v1').rstrip('/')
    except Exception:
        base_url = 'http://localhost:8000/api/v1'
    st.warning(f"后端服务暂未就绪，将继续加载页面。请确认 {base_url}/health 或 http://127.0.0.1:8000/api/v1/health 可访问后刷新。")

from streamlit_app.utils import render_health_banner, render_env_banner
render_health_banner()
render_env_banner()


# ==================== 自定义CSS ====================
st.markdown("""
<style>
    /* 主标题样式 */
    .main-title {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    
    /* 卡片样式 */
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    
    /* 状态标签 */
    .status-success { color: #28a745; font-weight: bold; }
    .status-warning { color: #ffc107; font-weight: bold; }
    .status-error { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)


# ==================== 侧边栏 ====================
with st.sidebar:
    st.markdown("### 🛡️ OrionX")
    st.markdown("---")
    
    # 用户信息
    st.markdown("#### 👤 用户信息")
    st.info("**用户**: Admin\n**角色**: 系统管理员")
    
    st.markdown("---")
    
    # 导航菜单
    st.markdown("#### 📋 功能导航")
    
    page = st.selectbox(
        "选择页面",
        [
            "📊 系统仪表板",
            "📥 OFAC数据下载",
            "🔍 制裁筛查",
            "🗄️ 数据库结构查看",
            "📋 数据查询预览",
            "👤 客户管理",
            "💰 交易监控",
            "🚨 预警中心",
            "📝 案例调查",
            "📄 SAR报告",
            "⚙️ 系统配置",
            "📈 审计日志"
        ],
        index=0
    )
    
    st.markdown("---")
    
    # 系统状态
    st.markdown("#### 💡 系统状态")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("OFAC数据", "最新", delta="已更新")
    with col2:
        st.metric("系统状态", "正常", delta="运行中")


# ==================== 主内容区 ====================

if page == "📊 系统仪表板":
    st.markdown('<div class="main-title">📊 系统仪表板</div>', unsafe_allow_html=True)
    
    # 关键指标
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="总客户数",
            value="12,345",
            delta="+123 本月"
        )
    
    with col2:
        st.metric(
            label="今日交易",
            value="5,678",
            delta="+12.5%"
        )
    
    with col3:
        st.metric(
            label="活跃预警",
            value="45",
            delta="-5 较昨日"
        )
    
    with col4:
        st.metric(
            label="制裁匹配",
            value="3",
            delta="需审核"
        )
    
    st.markdown("---")
    
    # 欢迎信息
    st.info("""
    ### 👋 欢迎使用 OrionX 反洗钱合规管理系统
    
    **当前版本**: v1.0.0  
    **系统状态**: 正常运行  
    **OFAC数据**: 已同步到最新版本
    
    请从左侧菜单选择功能页面开始使用。
    """)

elif page == "📥 OFAC数据下载":
    from streamlit_app.pages.ofac_download_api import render_ofac_download_page
    render_ofac_download_page()

elif page == "🔍 制裁筛查":
    from streamlit_app.pages.screening_api import render_screening_page
    render_screening_page()

elif page == "🗄️ 数据库结构查看":
    st.markdown('<div class="main-title">🗄️ 数据库结构查看</div>', unsafe_allow_html=True)
    
    table_category = st.selectbox(
        "选择表分类",
        ["OFAC核心表", "OFAC关联表", "筛查相关表", "业务数据表", "审计日志表"]
    )
    
    st.info(f"**{table_category}** 的表结构将在此显示")

elif page == "🔍 数据查询预览":
    st.markdown('<div class="main-title">🔍 数据查询预览</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_value = st.text_input("搜索值", placeholder="输入姓名、UID或其他信息")
    
    with col2:
        search_type = st.selectbox("类型", ["Individual", "Entity", "Vessel", "全部"])
    
    if st.button("🔍 查询"):
        st.info("查询功能开发中...")
    
    # 分页控制
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        page_num = st.selectbox("页码", list(range(1, 11)), index=0)
    
    st.info(f"显示第 {page_num} 页，每页10条记录")

else:
    st.markdown(f'<div class="main-title">{page}</div>', unsafe_allow_html=True)
    st.info("此页面功能开发中...")


# ==================== 页脚 ====================
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    OrionX v1.0 | © 2025 OrionX Team
</div>
""", unsafe_allow_html=True)

