"""
实体搜索页面
使用全文索引搜索OFAC实体
"""

import streamlit as st
import sys
from pathlib import Path
from typing import Optional
import time
import pandas as pd

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from streamlit_app.utils.api_client import api_client
from streamlit_app.utils import render_health_banner, render_env_banner


def main():
    st.set_page_config(
        page_title="OFAC 实体搜索",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 OFAC 实体搜索")
    render_health_banner()
    render_env_banner()
    st.markdown("基于全文索引的快速实体检索（支持多数据源聚合查询）")
    
    # 搜索区域
    st.markdown("---")
    st.subheader("搜索条件")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input(
            "搜索关键词",
            placeholder="输入实体名称、公司名称等...",
            help="支持部分匹配和多词搜索"
        )
    
    with col2:
        search_limit = st.number_input(
            "结果数量",
            min_value=10,
            max_value=100,
            value=20,
            step=10
        )
    
    # 过滤条件
    with st.expander("高级过滤", expanded=False):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            data_source_filter = st.selectbox(
                "数据源",
                ["全部", "SDN_ENHANCED", "SDN_ADVANCED", "CONSOLIDATED"],
                help="选择特定的OFAC数据源"
            )
        
        with col2:
            list_type_filter = st.selectbox(
                "列表类型",
                ["全部", "SDN", "CONSOLIDATED"],
                help="选择列表类型"
            )
        
        with col3:
            party_type_filter = st.selectbox(
                "实体类型",
                ["全部", "individual", "entity", "vessel"],
                help="选择实体类型"
            )
    
    # 搜索按钮
    if st.button("🔍 搜索", type="primary", use_container_width=True):
        if not search_query:
            st.warning("请输入搜索关键词")
        else:
            with st.spinner("搜索中..."):
                last_err = None
                result = None
                # 构建缓存键
                cache_key = (
                    f"q={search_query}|src={data_source_filter}|list={list_type_filter}|"
                    f"type={party_type_filter}|limit={search_limit}"
                )
                # 初始化缓存容器
                if 'search_cache' not in st.session_state:
                    st.session_state['search_cache'] = {}
                cache_bucket = st.session_state['search_cache']
                # 重复查询去重：若缓存命中，直接使用
                if cache_key in cache_bucket:
                    result = cache_bucket[cache_key]
                else:
                    for _ in range(3):
                        try:
                            result = api_client.search_parties(
                                query=search_query,
                                data_source=data_source_filter if data_source_filter != "全部" else None,
                                list_type=list_type_filter if list_type_filter != "全部" else None,
                                party_type=party_type_filter if party_type_filter != "全部" else None,
                                limit=search_limit
                            )
                            # 缓存结果
                            cache_bucket[cache_key] = result
                            break
                        except Exception as e:
                            last_err = e
                            time.sleep(0.6)
                if result and result.get('status') == 'success':
                    data = result.get('data', {})
                    st.session_state['search_results'] = data
                    st.session_state['search_query'] = search_query
                else:
                    st.warning(f"搜索暂不可用，请稍后重试。原因: {last_err}")
    
    # 显示搜索结果
    if 'search_results' in st.session_state:
        st.markdown("---")
        data = st.session_state['search_results']
        items = data.get('items', [])
        total = data.get('total', 0)
        
        st.subheader(f"搜索结果")
        st.success(f"找到 **{total}** 条匹配结果（显示前 {len(items)} 条）")
        
        if items:
            # 转换为DataFrame
            df = pd.DataFrame([
                {
                    'ID': item['id'],
                    '名称': item['primary_name'],
                    '类型': item['party_type'],
                    '数据源': item['data_source'],
                    '列表': item['list_type'],
                    '相关性': f"{item.get('rank', 0):.4f}" if item.get('rank') else 'N/A',
                    '发布日期': item.get('publication_date', '')[:10] if item.get('publication_date') else ''
                }
                for item in items
            ])
            
            # 显示结果表格
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "ID": st.column_config.NumberColumn("ID", width="small"),
                    "名称": st.column_config.TextColumn("名称", width="large"),
                    "类型": st.column_config.TextColumn("类型", width="small"),
                    "数据源": st.column_config.TextColumn("数据源", width="medium"),
                    "列表": st.column_config.TextColumn("列表", width="small"),
                    "相关性": st.column_config.TextColumn("相关性", width="small"),
                    "发布日期": st.column_config.TextColumn("发布日期", width="small")
                }
            )
            
            # 查看详情
            st.markdown("---")
            st.subheader("查看详情")
            
            selected_id = st.selectbox(
                "选择要查看的实体",
                options=[item['id'] for item in items],
                format_func=lambda x: next(item['primary_name'] for item in items if item['id'] == x)
            )
            
            if st.button("查看完整信息", use_container_width=True):
                with st.spinner("加载详情..."):
                    try:
                        detail_result = api_client.get_party_detail(selected_id)
                    except Exception as e:
                        st.error(f"获取详情失败: {e}")
                        detail_result = None
                    
                    if detail_result and detail_result.get('status') == 'success':
                        detail_data = detail_result.get('data', {})
                        party = detail_data.get('party', {})
                        locations = detail_data.get('locations', [])
                        documents = detail_data.get('documents', [])
                        relationships = detail_data.get('relationships', {})
                        
                        # 基本信息
                        with st.expander("📋 基本信息", expanded=True):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.write(f"**名称:** {party.get('primary_name', '')}")
                                st.write(f"**实体类型:** {party.get('party_type', '')}")
                                st.write(f"**数据源:** {party.get('data_source', '')}")
                                st.write(f"**列表类型:** {party.get('list_type', '')}")
                            with col2:
                                st.write(f"**外部引用:** {party.get('external_ref', '')}")
                                st.write(f"**发布日期:** {party.get('publication_date', '')}")
                                st.write(f"**创建时间:** {party.get('created_at', '')}")
                                st.write(f"**更新时间:** {party.get('updated_at', '')}")
                        
                        # 关联地点
                        if locations:
                            with st.expander(f"📍 关联地点 ({len(locations)} 条)", expanded=True):
                                loc_df = pd.DataFrame([
                                    {
                                        '国家': loc.get('country', ''),
                                        '省/州': loc.get('admin1', ''),
                                        '市/区': loc.get('city', ''),
                                        '邮编': loc.get('postal_code', ''),
                                        '地址': loc.get('address_line', ''),
                                        '角色': loc.get('location_role', '')
                                    }
                                    for loc in locations
                                ])
                                st.dataframe(loc_df, use_container_width=True, hide_index=True)
                        
                        # 关联证件
                        if documents:
                            with st.expander(f"📄 关联证件 ({len(documents)} 条)", expanded=True):
                                doc_df = pd.DataFrame([
                                    {
                                        '证件类型': doc.get('document_type', ''),
                                        '证件号码': doc.get('document_number', ''),
                                        '签发国家': doc.get('issuing_country', ''),
                                        '签发机构': doc.get('issuing_authority', ''),
                                        '签发日期': doc.get('issue_date', ''),
                                        '过期日期': doc.get('expiration_date', '')
                                    }
                                    for doc in documents
                                ])
                                st.dataframe(doc_df, use_container_width=True, hide_index=True)
                        
                        # 关系
                        rel_from = relationships.get('from', [])
                        rel_to = relationships.get('to', [])
                        
                        if rel_from or rel_to:
                            with st.expander(f"🔗 关系网络 ({len(rel_from) + len(rel_to)} 条)", expanded=True):
                                if rel_from:
                                    st.markdown("**作为源方的关系:**")
                                    rel_from_df = pd.DataFrame([
                                        {
                                            '关系类型': rel.get('relationship_type', ''),
                                            '目标实体': rel.get('target_name', ''),
                                            '目标类型': rel.get('target_type', '')
                                        }
                                        for rel in rel_from
                                    ])
                                    st.dataframe(rel_from_df, use_container_width=True, hide_index=True)
                                
                                if rel_to:
                                    st.markdown("**作为目标方的关系:**")
                                    rel_to_df = pd.DataFrame([
                                        {
                                            '源实体': rel.get('source_name', ''),
                                            '源类型': rel.get('source_type', ''),
                                            '关系类型': rel.get('relationship_type', '')
                                        }
                                        for rel in rel_to
                                    ])
                                    st.dataframe(rel_to_df, use_container_width=True, hide_index=True)
        else:
            st.info("未找到匹配的结果")
    
    # 侧边栏 - 搜索技巧
    with st.sidebar:
        st.markdown("### 💡 搜索技巧")
        st.markdown("""
        - **部分匹配**: 输入名称的一部分即可
        - **多词搜索**: 输入多个关键词，空格分隔
        - **大小写不敏感**: 搜索时不区分大小写
        - **相关性排序**: 结果按相关性和发布日期排序
        """)
        
        st.markdown("### 📊 数据源说明")
        st.markdown("""
        - **SDN_ENHANCED**: 增强版SDN数据
        - **SDN_ADVANCED**: 高级版SDN数据
        - **CONSOLIDATED**: 综合制裁名单
        """)


if __name__ == "__main__":
    main()

