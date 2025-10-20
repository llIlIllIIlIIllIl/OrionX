"""
制裁筛查页面 (API 版本)
Sanctions Screening Page (API Version)
"""

import streamlit as st
import pandas as pd
from datetime import datetime, date
from pathlib import Path
import sys

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import time
from streamlit_app.utils.api_client import api_client
from streamlit_app.utils import render_health_banner, render_env_banner


def render_screening_page():
    """渲染制裁筛查页面"""
    
    st.title("🔍 制裁筛查引擎")
    render_health_banner()
    render_env_banner()
    
    # 创建Tab
    tab1, tab2, tab3 = st.tabs([
        "🔍 实时筛查",
        "📊 筛查历史",
        "⚙️ 筛查配置"
    ])
    
    # Tab 1: 实时筛查
    with tab1:
        render_screening_tab()
    
    # Tab 2: 筛查历史
    with tab2:
        render_history_tab()
    
    # Tab 3: 筛查配置
    with tab3:
        render_config_tab()


def render_screening_tab():
    """Tab 1: 实时筛查"""

    def show_error(msg: str, detail: str = "") -> None:
        st.error(msg)
        if detail:
            st.caption(detail)
    
    st.subheader("🔍 客户筛查")
    st.info("输入客户信息进行实时制裁名单筛查")
    
    with st.form("screening_form"):
        # 基本信息
        st.markdown("### 基本信息")
        col1, col2 = st.columns(2)
        
        with col1:
            customer_name = st.text_input(
                "客户姓名 *",
                placeholder="例如: John DOE",
                help="必填项"
            )
            customer_type = st.selectbox(
                "客户类型 *",
                ["individual", "entity", "vessel"],
                format_func=lambda x: {
                    "individual": "个人",
                    "entity": "实体/公司",
                    "vessel": "船舶"
                }[x]
            )
        
        with col2:
            customer_dob = st.date_input(
                "出生日期",
                value=None,
                help="可选项，有助于提高匹配准确度"
            )
            customer_nationality = st.text_input(
                "国籍",
                placeholder="例如: United States"
            )
        
        # 附加信息
        st.markdown("### 附加信息（可选）")
        col3, col4 = st.columns(2)
        
        with col3:
            customer_id_number = st.text_input(
                "证件号码",
                placeholder="例如: A1234567"
            )
        
        with col4:
            customer_address = st.text_area(
                "地址",
                placeholder="例如: 123 Main St, New York, NY",
                height=80
            )
        
        # 筛查配置
        st.markdown("### 筛查配置")
        col5, col6, col7 = st.columns(3)
        
        with col5:
            match_threshold = st.slider(
                "匹配阈值",
                min_value=0,
                max_value=100,
                value=85,
                help="匹配分数阈值，高于此值才认为匹配"
            )
        
        with col6:
            enable_fuzzy = st.checkbox("启用模糊匹配", value=True)
            enable_phonetic = st.checkbox("启用语音匹配", value=True)
        
        with col7:
            check_50_percent = st.checkbox("检查50%规则", value=True)
        
        # 提交按钮
        submitted = st.form_submit_button("🚀 开始筛查", type="primary", use_container_width=True)
        
        if submitted:
            if not customer_name:
                st.error("❌ 客户姓名是必填项")
            else:
                # 准备请求数据
                customer_data = {
                    "name": customer_name,
                    "type": customer_type
                }
                
                if customer_dob:
                    customer_data["date_of_birth"] = customer_dob.isoformat()
                if customer_nationality:
                    customer_data["nationality"] = customer_nationality
                if customer_id_number:
                    customer_data["id_number"] = customer_id_number
                if customer_address:
                    customer_data["address"] = customer_address
                
                screening_config = {
                    "match_threshold": match_threshold,
                    "enable_fuzzy": enable_fuzzy,
                    "enable_phonetic": enable_phonetic,
                    "check_50_percent_rule": check_50_percent
                }
                
                # 调用 API
                with st.spinner("正在筛查中..."):
                    last_err = None
                    response = None
                    for _ in range(3):
                        try:
                            response = api_client.perform_screening(
                                customer=customer_data,
                                screening_config=screening_config
                            )
                            break
                        except Exception as e:
                            last_err = e
                            time.sleep(0.6)
                    if response and response.get('status') == 'success':
                        display_screening_result(response['data'])
                    elif response:
                        show_error("❌ 筛查失败", response.get('message', '未知错误'))
                    else:
                        show_error("后端暂不可用，请稍后重试。", str(last_err))


def display_screening_result(data: dict):
    """显示筛查结果"""
    
    st.markdown("---")
    st.markdown("## 📋 筛查结果")
    
    # 结果摘要
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("筛查ID", data['screening_id'])
    
    with col2:
        risk_level = data['risk_level']
        risk_color = {
            'CLEAR': '🟢',
            'LOW': '🟡',
            'MEDIUM': '🟠',
            'HIGH': '🔴',
            'CRITICAL': '⚫'
        }.get(risk_level, '⚪')
        st.metric("风险等级", f"{risk_color} {risk_level}")
    
    with col3:
        match_status = "✅ 有匹配" if data['match_found'] else "❌ 无匹配"
        st.metric("匹配状态", match_status)
    
    with col4:
        st.metric("匹配数量", len(data['matches']))

    with col5:
        # 优先从返回数据读取客户类型；若无则显示“未知”
        customer_type = data.get('customer', {}).get('type') or data.get('customer_type') or '未知'
        mapping = {"individual": "个人", "entity": "实体/公司", "vessel": "船舶"}
        st.metric("客户类型", mapping.get(customer_type, customer_type))
    
    # 匹配详情
    if data['matches']:
        st.markdown("### 🎯 匹配详情")
        
        for idx, match in enumerate(data['matches'], 1):
            with st.expander(f"匹配 #{idx} - {match['sdn_name']} (得分: {match['match_score']:.2f})"):
                col_a, col_b = st.columns(2)
                
                with col_a:
                    st.markdown(f"""
                    - **SDN UID**: {match['sdn_uid']}
                    - **SDN 姓名**: {match['sdn_name']}
                    - **匹配得分**: {match['match_score']:.2f}
                    - **匹配类型**: {match['match_type']}
                    """)
                
                with col_b:
                    st.markdown(f"""
                    - **SDN 类型**: {match['sdn_type']}
                    - **制裁项目**: {', '.join(match['programs'])}
                    """)
                
                if match.get('additional_info'):
                    st.json(match['additional_info'])
    
    # 50%规则检查
    if data.get('fifty_percent_check', {}).get('applicable'):
        st.markdown("### ⚠️ 50%规则检查")
        st.warning("此实体受50%规则约束")
        
        blocked_ownership = data['fifty_percent_check'].get('blocked_ownership', [])
        if blocked_ownership:
            st.dataframe(pd.DataFrame(blocked_ownership))
    
    # 导出选项
    st.markdown("---")
    col_export1, col_export2 = st.columns([3, 1])
    
    with col_export2:
        if st.button("📥 导出结果", use_container_width=True):
            st.download_button(
                label="下载 JSON",
                data=str(data),
                file_name=f"screening_{data['screening_id']}.json",
                mime="application/json"
            )


def render_history_tab():
    """Tab 2: 筛查历史"""

    def show_error(msg: str, detail: str = "") -> None:
        st.error(msg)
        if detail:
            st.caption(detail)
    
    st.subheader("📊 筛查历史")
    
    # 过滤选项
    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
    
    with col1:
        risk_filter = st.selectbox(
            "风险等级过滤",
            ["全部", "CRITICAL", "HIGH", "MEDIUM", "LOW", "CLEAR"]
        )
    
    with col2:
        page_size = st.selectbox(
            "每页显示",
            [10, 20, 50, 100],
            index=1
        )
    
    with col3:
        customer_type_filter = st.selectbox(
            "客户类型过滤",
            ["全部", "individual", "entity", "vessel"],
            index=0
        )

    with col4:
        st.write("")  # 占位
        if st.button("🔄 刷新", use_container_width=True):
            st.rerun()
    
    # 分页
    if 'screening_page' not in st.session_state:
        st.session_state.screening_page = 1
    
    try:
        # 调用 API
        params = {
            'page': st.session_state.screening_page,
            'limit': page_size
        }
        
        if risk_filter != "全部":
            params['risk_level'] = risk_filter
        
        # 轻量重试 + 短期缓存
        last_err = None
        response = None
        cache_key = f"screening_history_{params['page']}_{params['limit']}_{params.get('risk_level','ALL')}"
        if 'screening_cache' not in st.session_state:
            st.session_state['screening_cache'] = {}
        cache_bucket = st.session_state['screening_cache']
        if cache_key in cache_bucket:
            response = cache_bucket[cache_key]
        else:
            for _ in range(3):
                try:
                    response = api_client.get_screening_history(**params)
                    # 写入短期缓存
                    cache_bucket[cache_key] = response
                    break
                except Exception as e:
                    last_err = e
                    time.sleep(0.6)

        if response and response['status'] == 'success':
            data = response['data']
            
            if data.get('results'):
                # 显示数据表
                df = pd.DataFrame(data['results'])
                # 前端侧客户类型过滤（字段名兼容几种可能）
                if customer_type_filter != "全部":
                    possible_cols = [
                        'customer_type', 'type', 'customer.type'
                    ]
                    col_found = None
                    for c in possible_cols:
                        if c in df.columns:
                            col_found = c
                            break
                    if col_found:
                        df = df[df[col_found] == customer_type_filter]
                    else:
                        st.info("找不到客户类型字段，已跳过类型过滤")
                st.dataframe(df, use_container_width=True, height=400)
                
                # 分页控制
                total_pages = (data['total'] + page_size - 1) // page_size
                
                col_prev, col_info, col_next = st.columns([1, 2, 1])
                
                with col_prev:
                    if st.button("⬅️ 上一页", disabled=st.session_state.screening_page <= 1):
                        st.session_state.screening_page -= 1
                        st.rerun()
                
                with col_info:
                    st.info(f"第 {st.session_state.screening_page} / {total_pages} 页，共 {data['total']} 条记录")
                
                with col_next:
                    if st.button("下一页 ➡️", disabled=st.session_state.screening_page >= total_pages):
                        st.session_state.screening_page += 1
                        st.rerun()
            else:
                st.info("暂无筛查历史记录")
        else:
            show_error("筛查历史暂不可用，请稍后刷新。", str(last_err))
    except Exception as e:
        show_error("❌ 加载筛查历史失败", str(e))


def render_config_tab():
    """Tab 3: 筛查配置"""
    
    st.subheader("⚙️ 筛查配置")
    
    st.info("配置默认的筛查参数和算法设置")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 匹配算法")
        
        enable_exact = st.checkbox("精确匹配", value=True, disabled=True, help="始终启用")
        enable_fuzzy = st.checkbox("模糊匹配 (FuzzyWuzzy)", value=True)
        enable_levenshtein = st.checkbox("编辑距离 (Levenshtein)", value=True)
        enable_token = st.checkbox("Token 匹配", value=True)
        enable_phonetic = st.checkbox("语音匹配 (Phonetic)", value=True)
        
        st.markdown("### 匹配阈值")
        
        threshold_critical = st.slider("CRITICAL 阈值", 0, 100, 95)
        threshold_high = st.slider("HIGH 阈值", 0, 100, 85)
        threshold_medium = st.slider("MEDIUM 阈值", 0, 100, 70)
        threshold_low = st.slider("LOW 阈值", 0, 100, 50)
    
    with col2:
        st.markdown("### 50% 规则")
        
        enable_50_rule = st.checkbox("启用50%规则检查", value=True)
        ownership_threshold = st.number_input(
            "所有权阈值 (%)",
            min_value=0.0,
            max_value=100.0,
            value=50.0,
            step=0.1
        )
        
        st.markdown("### 批量筛查")
        
        batch_size = st.number_input(
            "批量筛查最大数量",
            min_value=1,
            max_value=10000,
            value=1000,
            step=100
        )
        
        parallel_screening = st.checkbox("启用并行筛查", value=True)
        
        if parallel_screening:
            workers = st.number_input(
                "并行工作进程数",
                min_value=1,
                max_value=16,
                value=4
            )
    
    st.markdown("---")
    
    if st.button("💾 保存配置", type="primary", use_container_width=True):
        config = {
            "algorithms": {
                "exact": enable_exact,
                "fuzzy": enable_fuzzy,
                "levenshtein": enable_levenshtein,
                "token": enable_token,
                "phonetic": enable_phonetic
            },
            "thresholds": {
                "critical": threshold_critical,
                "high": threshold_high,
                "medium": threshold_medium,
                "low": threshold_low
            },
            "fifty_percent_rule": {
                "enabled": enable_50_rule,
                "threshold": ownership_threshold
            },
            "batch": {
                "max_size": batch_size,
                "parallel": parallel_screening,
                "workers": workers if parallel_screening else 1
            }
        }
        
        # 保存到 session_state
        st.session_state.screening_config = config
        st.success("✅ 配置已保存")


if __name__ == "__main__":
    render_screening_page()

