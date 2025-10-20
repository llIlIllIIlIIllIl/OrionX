"""
50%规则检查页面
OFAC 50% Rule Compliance Checker
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from typing import List, Dict, Any
import json

import time
from streamlit_app.utils.api_client import api_client
from streamlit_app.utils import render_health_banner, render_env_banner


def main():
    """50%规则检查主页面"""
    st.set_page_config(
        page_title="50%规则检查 - OrionX",
        page_icon="📊",
        layout="wide"
    )
    
    st.title("📊 50%规则检查")
    render_health_banner()
    render_env_banner()
    st.markdown("检查实体是否被SDN实体控制50%或以上所有权")
    
    # 创建标签页
    tab1, tab2, tab3 = st.tabs(["🔍 单实体检查", "📋 批量检查", "📈 合规报告"])
    
    with tab1:
        single_entity_check()
    
    with tab2:
        batch_entity_check()
    
    with tab3:
        compliance_reports()


def single_entity_check():
    """单实体50%规则检查"""
    st.header("🔍 单实体检查")
    
    with st.form("single_entity_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            entity_name = st.text_input(
                "实体名称",
                placeholder="请输入实体名称",
                help="要检查的实体名称"
            )
        
        with col2:
            entity_type = st.selectbox(
                "实体类型",
                options=["entity", "individual"],
                help="选择实体类型"
            )
        
        submitted = st.form_submit_button("开始检查", use_container_width=True)
        
        if submitted:
            if not entity_name:
                st.error("请输入实体名称")
                return
            
            with st.spinner("正在执行50%规则检查..."):
                last_err = None
                result = None
                # 短期缓存（单实体）
                if 'fifty_cache' not in st.session_state:
                    st.session_state['fifty_cache'] = {}
                cache_bucket = st.session_state['fifty_cache']
                cache_key = f"single|{entity_name}|{entity_type}"
                if cache_key in cache_bucket:
                    result = cache_bucket[cache_key]
                else:
                    for _ in range(3):
                        try:
                            result = api_client.check_fifty_percent_rule(
                                entity_name=entity_name,
                                entity_type=entity_type
                            )
                            cache_bucket[cache_key] = result
                            break
                        except Exception as e:
                            last_err = e
                            time.sleep(0.6)
                if result and result.get('status') == 'success':
                    display_single_result(result['data'])
                elif result:
                    st.error(f"检查失败: {result.get('message', '未知错误')}")
                else:
                    st.warning(f"检查暂不可用，请稍后重试。原因: {last_err}")


def display_single_result(data: Dict[str, Any]):
    """显示单实体检查结果"""
    st.success("✅ 检查完成")
    
    # 基本信息
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("实体名称", data['entity_name'])
    
    with col2:
        st.metric("实体类型", data['entity_type'])
    
    with col3:
        status = "🚫 被阻断" if data['is_blocked'] else "✅ 合规"
        st.metric("合规状态", status)
    
    with col4:
        st.metric("SDN所有权", f"{data['total_ownership']:.1f}%")
    
    # 详细结果
    if data['is_applicable']:
        if data['is_blocked']:
            st.error("⚠️ 该实体被50%规则阻断")
            
            # 显示被阻断的所有者
            if data['blocked_owners']:
                st.subheader("🚫 阻断的所有者")
                blocked_df = pd.DataFrame([
                    {
                        '所有者名称': owner['name'],
                        '所有权比例': f"{owner['percentage']:.1f}%",
                        '所有权类型': owner['type'],
                        'UID': owner['uid']
                    } for owner in data['blocked_owners']
                ])
                st.dataframe(blocked_df, use_container_width=True)
        else:
            st.success("✅ 该实体符合50%规则要求")
    
    # 所有权链
    if data['ownership_chain']:
        st.subheader("🔗 所有权链")
        ownership_df = pd.DataFrame(data['ownership_chain'])
        st.dataframe(ownership_df, use_container_width=True)
        
        # 可视化所有权链
        if len(ownership_df) > 0:
            fig = px.pie(
                ownership_df, 
                values='percentage', 
                names='owner',
                title="所有权分布",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig, use_container_width=True)


def batch_entity_check():
    """批量50%规则检查"""
    st.header("📋 批量检查")
    
    # 输入方式选择
    input_method = st.radio(
        "选择输入方式",
        ["手动输入", "文件上传"],
        horizontal=True
    )
    
    if input_method == "手动输入":
        manual_batch_input()
    else:
        file_batch_input()


def manual_batch_input():
    """手动批量输入"""
    st.subheader("手动输入实体列表")
    
    # 示例数据
    st.markdown("**示例格式:**")
    example_data = [
        {"name": "ABC Corporation", "type": "entity"},
        {"name": "John Smith", "type": "individual"},
        {"name": "XYZ Holdings", "type": "entity"}
    ]
    st.json(example_data)
    
    # 文本输入
    entities_text = st.text_area(
        "输入实体列表 (JSON格式)",
        value=json.dumps(example_data, indent=2, ensure_ascii=False),
        height=200,
        help="每行一个实体，包含name和type字段"
    )
    
    if st.button("开始批量检查", use_container_width=True):
        try:
            entities = json.loads(entities_text)
            if not isinstance(entities, list):
                st.error("请输入有效的实体列表")
                return
            
            with st.spinner("正在执行批量50%规则检查..."):
                # 短期缓存（批量）
                if 'fifty_cache' not in st.session_state:
                    st.session_state['fifty_cache'] = {}
                cache_bucket = st.session_state['fifty_cache']
                cache_key = "batch|" + json.dumps(entities, ensure_ascii=False, sort_keys=True)
                if cache_key in cache_bucket:
                    result = cache_bucket[cache_key]
                else:
                    result = api_client.batch_check_fifty_percent_rule(entities)
                    cache_bucket[cache_key] = result
                
                if result['status'] == 'success':
                    display_batch_results(result['data'])
                else:
                    st.error(f"批量检查失败: {result.get('message', '未知错误')}")
                    
        except json.JSONDecodeError:
            st.error("JSON格式错误，请检查输入")
        except Exception as e:
            st.error(f"批量检查失败: {str(e)}")


def file_batch_input():
    """文件批量输入"""
    st.subheader("文件上传")
    
    uploaded_file = st.file_uploader(
        "上传实体列表文件",
        type=['csv', 'xlsx', 'json'],
        help="支持CSV、Excel、JSON格式"
    )
    
    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith('.xlsx'):
                df = pd.read_excel(uploaded_file)
            elif uploaded_file.name.endswith('.json'):
                df = pd.read_json(uploaded_file)
            else:
                st.error("不支持的文件格式")
                return
            
            # 显示预览
            st.subheader("文件预览")
            st.dataframe(df.head(), use_container_width=True)
            
            # 列映射
            st.subheader("列映射")
            col1, col2 = st.columns(2)
            
            with col1:
                name_col = st.selectbox("实体名称列", df.columns)
            
            with col2:
                type_col = st.selectbox("实体类型列", df.columns)
            
            if st.button("开始批量检查", use_container_width=True):
                # 转换为API格式
                entities = []
                for _, row in df.iterrows():
                    entities.append({
                        "name": str(row[name_col]),
                        "type": str(row[type_col]) if type_col in df.columns else "entity"
                    })
                
                with st.spinner("正在执行批量50%规则检查..."):
                    last_err = None
                    result = None
                    for _ in range(3):
                        try:
                            result = api_client.batch_check_fifty_percent_rule(entities)
                            break
                        except Exception as e:
                            last_err = e
                            time.sleep(0.6)
                    if result and result.get('status') == 'success':
                        display_batch_results(result['data'])
                    elif result:
                        st.error(f"批量检查失败: {result.get('message', '未知错误')}")
                    else:
                        st.warning(f"批量检查暂不可用，请稍后重试。原因: {last_err}")
                with st.spinner("正在执行批量50%规则检查..."):
                    last_err = None
                    result = None
                    for _ in range(3):
                        try:
                            result = api_client.batch_check_fifty_percent_rule(entities)
                            break
                        except Exception as e:
                            last_err = e
                            time.sleep(0.6)
                    if result and result.get('status') == 'success':
                        display_batch_results(result['data'])
                    elif result:
                        st.error(f"批量检查失败: {result.get('message', '未知错误')}")
                    else:
                        st.warning(f"批量检查暂不可用，请稍后重试。原因: {last_err}")
                        
        except Exception as e:
            st.error(f"文件处理失败: {str(e)}")


def display_batch_results(data: Dict[str, Any]):
    """显示批量检查结果"""
    results = data['results']
    report = data['compliance_report']
    
    # 汇总信息
    st.success("✅ 批量检查完成")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("总实体数", report['summary']['total_entities'])
    
    with col2:
        st.metric("被阻断实体", report['summary']['blocked_entities'])
    
    with col3:
        st.metric("阻断比例", f"{report['summary']['blocked_percentage']:.1f}%")
    
    with col4:
        st.metric("适用实体", report['summary']['applicable_entities'])
    
    # 结果表格
    st.subheader("📊 检查结果")
    results_df = pd.DataFrame([
        {
            '实体名称': r['entity_name'],
            '实体类型': r['entity_type'],
            '是否阻断': '🚫 是' if r['is_blocked'] else '✅ 否',
            'SDN所有权': f"{r['total_ownership']:.1f}%",
            '阻断所有者数': len(r['blocked_owners'])
        } for r in results
    ])
    st.dataframe(results_df, use_container_width=True)
    
    # 被阻断的实体详情
    blocked_entities = [r for r in results if r['is_blocked']]
    if blocked_entities:
        st.subheader("🚫 被阻断的实体")
        
        for entity in blocked_entities:
            with st.expander(f"🚫 {entity['entity_name']} (SDN所有权: {entity['total_ownership']:.1f}%)"):
                if entity['blocked_owners']:
                    blocked_df = pd.DataFrame([
                        {
                            '所有者名称': owner['name'],
                            '所有权比例': f"{owner['percentage']:.1f}%",
                            '所有权类型': owner['type']
                        } for owner in entity['blocked_owners']
                    ])
                    st.dataframe(blocked_df, use_container_width=True)
    
    # 合规建议
    if report['recommendations']:
        st.subheader("💡 合规建议")
        for i, recommendation in enumerate(report['recommendations'], 1):
            st.info(f"{i}. {recommendation}")


def compliance_reports():
    """合规报告"""
    st.header("📈 合规报告")
    
    st.info("📊 50%规则合规报告功能正在开发中...")
    
    # 这里可以添加历史报告查询、报告生成等功能
    st.markdown("""
    ### 功能规划
    
    - 📊 **历史报告查询**: 查看历史50%规则检查报告
    - 📈 **趋势分析**: 分析合规趋势和风险变化
    - 📋 **报告生成**: 生成合规报告和审计文档
    - 🔔 **告警设置**: 设置合规告警和通知
    """)


if __name__ == "__main__":
    main()
