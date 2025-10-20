"""
OFAC 数据下载页面 (API 版本)
OFAC Data Download Page (API Version)
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path
import sys

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import time
from streamlit_app.utils.api_client import api_client
from streamlit_app.utils import render_health_banner, render_env_banner


def render_ofac_download_page():
    """渲染 OFAC 数据下载页面"""
    
    st.title("📥 OFAC 数据下载")
    render_health_banner()
    render_env_banner()
    
    # 创建Tab
    tab1, tab2, tab3 = st.tabs([
        "📥 数据下载",
        "📊 下载历史",
        "📈 数据统计"
    ])
    
    # Tab 1: 数据下载
    with tab1:
        render_download_tab()
    
    # Tab 2: 下载历史
    with tab2:
        render_history_tab()
    
    # Tab 3: 数据统计
    with tab3:
        render_stats_tab()


def render_download_tab():
    """Tab 1: 数据下载"""
    
    st.subheader("📥 下载 OFAC 制裁数据")
    
    st.info("从 OFAC 官网下载最新的制裁名单数据")
    
    # 数据源选择
    st.markdown("### 数据源选择")
    
    data_type = st.selectbox(
        "选择数据类型",
        ["sdn_enhanced", "sdn_advanced", "consolidated"],
        format_func=lambda x: {
            "sdn_enhanced": "SDN Enhanced XML (推荐)",
            "sdn_advanced": "SDN Advanced XML",
            "consolidated": "Consolidated Sanctions List"
        }[x]
    )
    
    # 数据源说明
    data_info = {
        "sdn_enhanced": {
            "title": "SDN Enhanced XML",
            "description": "增强型SDN名单，包含完整的别名、地址、证件等信息",
            "file_size": "~100 MB",
            "recommended": True
        },
        "sdn_advanced": {
            "title": "SDN Advanced XML",
            "description": "高级SDN名单，包含额外的结构化数据",
            "file_size": "~50 MB",
            "recommended": False
        },
        "consolidated": {
            "title": "Consolidated Sanctions List",
            "description": "综合制裁名单，包含SDN及所有非SDN制裁名单",
            "file_size": "~20 MB",
            "recommended": True
        }
    }
    
    info = data_info[data_type]
    
    with st.expander("ℹ️ 数据源详情"):
        st.markdown(f"""
        **{info['title']}**
        
        {info['description']}
        
        - 文件大小: {info['file_size']}
        - 推荐使用: {'✅ 是' if info['recommended'] else '❌ 否'}
        """)
    
    # 下载选项
    st.markdown("### 下载选项")
    
    col1, col2 = st.columns(2)
    
    with col1:
        validate = st.checkbox(
            "XSD 验证",
            value=True,
            help="下载后使用 XSD Schema 验证数据完整性"
        )
    
    with col2:
        auto_load = st.checkbox(
            "自动入库",
            value=True,
            help="验证通过后自动解析并入库到数据库"
        )
    
    # 下载按钮
    st.markdown("---")

    if 'downloading' not in st.session_state:
        st.session_state['downloading'] = False
    
    download_disabled = st.session_state['downloading']
    
    if st.button("🚀 开始下载", type="primary", use_container_width=True, disabled=download_disabled):
        st.session_state['downloading'] = True
        progress = st.progress(0)
        progress.progress(10)
        st.info("已触发下载任务…")
        with st.spinner("正在下载 OFAC 数据..."):
            last_err = None
            response = None
            for _ in range(3):
                try:
                    # 分段推进：40→70→100（成功后）
                    progress.progress(40)
                    response = api_client.download_ofac_data(
                        data_type=data_type,
                        validate=validate,
                        auto_load=auto_load,
                        timeout=60.0
                    )
                    break
                except Exception as e:
                    last_err = e
                    time.sleep(0.8)
                    progress.progress(min(90, progress._prog + 15) if hasattr(progress, '_prog') else 70)
            if response and response.get('status') == 'success':
                progress.progress(100)
                data = response['data']
                st.success(f"✅ {response.get('message', '下载成功')}")
                st.markdown("### 📋 下载详情")
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("下载ID", data['download_id'])
                    st.metric("文件名", data['file_name'])
                with col_b:
                    file_size_mb = data['file_size'] / (1024 * 1024)
                    st.metric("文件大小", f"{file_size_mb:.2f} MB")
                    st.metric("MD5校验", data['md5_hash'][:16] + "...")
                with col_c:
                    st.metric("记录数", data.get('record_count', 'N/A'))
                    st.metric("验证状态", data.get('validation_status', 'N/A'))
                # 成功后自动切换到下载历史并刷新
                st.session_state['downloading'] = False
                st.info("正在跳转到下载历史...")
                st.rerun()
            elif response:
                progress.progress(100)
                st.session_state['downloading'] = False
                st.error(f"❌ 下载失败: {response.get('message', '未知错误')}")
            else:
                progress.progress(100)
                st.session_state['downloading'] = False
                st.warning(f"下载暂不可用，请稍后重试。原因: {last_err}")

    # 实时进度展示（轮询后端进度端点）
    if st.session_state.get('downloading'):
        plc = st.empty()
        try:
            import requests
            resp = requests.get(f"{api_client.base_url}/ofac/download/progress", timeout=1, proxies={"http": None, "https": None})
            if resp.ok:
                data = resp.json().get('data', {})
                if data.get('running'):
                    downloaded = data.get('downloaded', 0)
                    total = data.get('total', 0)
                    if total > 0:
                        plc.info(f"进度: {downloaded/1024/1024:.2f} / {total/1024/1024:.2f} MB")
                    else:
                        plc.info(f"已下载: {downloaded/1024/1024:.2f} MB")
        except Exception:
            pass


def render_history_tab():
    """Tab 2: 下载历史"""
    
    st.subheader("📊 下载历史记录")
    
    # 刷新按钮
    col_refresh, col_space = st.columns([1, 5])
    with col_refresh:
        if st.button("🔄 刷新"):
            st.rerun()
    
    # 分页
    if 'download_page' not in st.session_state:
        st.session_state.download_page = 1
    
    page_size = st.selectbox("每页显示", [10, 20, 50, 100], index=1, key="download_page_size")
    
    try:
        # 调用 API（轻量重试 + 短期缓存）
        last_err = None
        response = None
        cache_key = f"download_history_{st.session_state.download_page}_{page_size}"
        if 'download_cache' not in st.session_state:
            st.session_state['download_cache'] = {}
        cache_bucket = st.session_state['download_cache']
        if cache_key in cache_bucket:
            response = cache_bucket[cache_key]
        else:
            for _ in range(3):
                try:
                    response = api_client.get_download_history(
                        page=st.session_state.download_page,
                        limit=page_size
                    )
                    cache_bucket[cache_key] = response
                    break
                except Exception as e:
                    last_err = e
                    time.sleep(0.6)
        
        if response['status'] == 'success':
            data = response['data']
            
            if data['downloads']:
                # 转换为 DataFrame
                df = pd.DataFrame(data['downloads'])
                
                # 格式化
                df['download_time'] = pd.to_datetime(df['download_time']).dt.strftime('%Y-%m-%d %H:%M:%S')
                df['file_size_mb'] = (df['file_size'] / (1024 * 1024)).round(2)
                
                # 重命名列
                df_display = df[[
                    'id', 'file_name', 'file_size_mb', 
                    'download_time', 'record_count', 'status'
                ]].rename(columns={
                    'id': 'ID',
                    'file_name': '文件名',
                    'file_size_mb': '文件大小(MB)',
                    'download_time': '下载时间',
                    'record_count': '记录数',
                    'status': '状态'
                })
                
                # 显示表格
                st.dataframe(
                    df_display,
                    use_container_width=True,
                    height=400,
                    column_config={
                        "状态": st.column_config.TextColumn(
                            "状态",
                            help="下载状态"
                        )
                    }
                )
                
                # 分页控制
                total_pages = (data['total'] + page_size - 1) // page_size
                
                col_prev, col_info, col_next = st.columns([1, 2, 1])
                
                with col_prev:
                    if st.button("⬅️ 上一页", disabled=st.session_state.download_page <= 1):
                        st.session_state.download_page -= 1
                        st.rerun()
                
                with col_info:
                    st.info(f"第 {st.session_state.download_page} / {total_pages} 页，共 {data['total']} 条记录")
                
                with col_next:
                    if st.button("下一页 ➡️", disabled=st.session_state.download_page >= total_pages):
                        st.session_state.download_page += 1
                        st.rerun()
                
                # 统计信息
                st.markdown("---")
                st.markdown("### 📈 统计信息")
                
                col_stat1, col_stat2, col_stat3 = st.columns(3)
                
                with col_stat1:
                    success_count = len(df[df['status'] == 'success'])
                    st.metric("成功下载", success_count)
                
                with col_stat2:
                    failed_count = len(df[df['status'] == 'failed'])
                    st.metric("失败下载", failed_count)
                
                with col_stat3:
                    total_size = df['file_size_mb'].sum()
                    st.metric("总下载量", f"{total_size:.2f} MB")
            else:
                st.info("暂无下载历史记录")
        
    except Exception as e:
        st.error(f"❌ 加载下载历史失败: {str(e)}")


def render_stats_tab():
    """Tab 3: 数据统计"""
    
    st.subheader("📈 数据库统计")
    
    try:
        # 调用 API
        response = api_client.get_database_stats()
        
        if response['status'] == 'success':
            data = response['data']
            
            # 总览
            st.markdown("### 📊 总览")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "SDN 条目总数",
                    f"{data['total_sdn_entries']:,}"
                )
            
            with col2:
                last_update = data.get('last_update')
                if last_update:
                    update_time = pd.to_datetime(last_update).strftime('%Y-%m-%d %H:%M')
                    st.metric("最后更新", update_time)
                else:
                    st.metric("最后更新", "N/A")
            
            with col3:
                st.metric("数据源", "OFAC")
            
            # 按类型统计
            if data.get('entries_by_type'):
                st.markdown("---")
                st.markdown("### 📋 按类型统计")
                
                type_df = pd.DataFrame(
                    list(data['entries_by_type'].items()),
                    columns=['类型', '数量']
                )
                
                # 添加中文标签
                type_mapping = {
                    'individual': '个人',
                    'entity': '实体/公司',
                    'vessel': '船舶'
                }
                type_df['类型'] = type_df['类型'].map(lambda x: type_mapping.get(x, x))
                
                col_chart1, col_chart2 = st.columns([2, 1])
                
                with col_chart1:
                    st.bar_chart(type_df.set_index('类型'))
                
                with col_chart2:
                    st.dataframe(type_df, use_container_width=True, hide_index=True)
            
            # 按制裁项目统计
            if data.get('entries_by_program'):
                st.markdown("---")
                st.markdown("### 🏷️ 按制裁项目统计 (Top 10)")
                
                program_df = pd.DataFrame(
                    list(data['entries_by_program'].items()),
                    columns=['制裁项目', '数量']
                ).sort_values('数量', ascending=False).head(10)
                
                col_chart3, col_chart4 = st.columns([2, 1])
                
                with col_chart3:
                    st.bar_chart(program_df.set_index('制裁项目'))
                
                with col_chart4:
                    st.dataframe(program_df, use_container_width=True, hide_index=True)
        
        else:
            st.error(f"❌ 获取统计信息失败: {response.get('message', '未知错误')}")
    
    except Exception as e:
        st.error(f"❌ 获取统计信息失败: {str(e)}")


if __name__ == "__main__":
    render_ofac_download_page()

