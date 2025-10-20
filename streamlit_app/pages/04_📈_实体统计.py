"""
实体统计仪表盘页面
展示 ofac_parties 的聚合统计视图
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import time
from backend.database.connection import db_manager
from streamlit_app.utils import render_health_banner, render_env_banner


def get_parties_overview():
    """获取 parties 概览统计"""
    with db_manager.get_cursor() as cur:
        # 总数统计
        cur.execute("""
            SELECT 
                COUNT(*) as total_parties,
                COUNT(DISTINCT data_source) as data_sources,
                COUNT(DISTINCT list_type) as list_types,
                MAX(publication_date) as latest_update
            FROM ofac_parties
        """)
        overview = cur.fetchone()
        
        # 按数据源统计
        cur.execute("""
            SELECT 
                data_source,
                COUNT(*) as count
            FROM ofac_parties
            GROUP BY data_source
            ORDER BY count DESC
        """)
        by_source = cur.fetchall()
        
        # 按实体类型统计
        cur.execute("""
            SELECT 
                party_type,
                COUNT(*) as count
            FROM ofac_parties
            GROUP BY party_type
            ORDER BY count DESC
        """)
        by_type = cur.fetchall()
        
        # 按列表类型统计
        cur.execute("""
            SELECT 
                list_type,
                COUNT(*) as count
            FROM ofac_parties
            GROUP BY list_type
            ORDER BY count DESC
        """)
        by_list = cur.fetchall()
        
        # 最近30天新增趋势
        cur.execute("""
            SELECT 
                DATE(publication_date) as date,
                COUNT(*) as count
            FROM ofac_parties
            WHERE publication_date >= CURRENT_DATE - INTERVAL '30 days'
            GROUP BY DATE(publication_date)
            ORDER BY date
        """)
        recent_trend = cur.fetchall()
    
    return {
        'overview': dict(overview),
        'by_source': [dict(row) for row in by_source],
        'by_type': [dict(row) for row in by_type],
        'by_list': [dict(row) for row in by_list],
        'recent_trend': [dict(row) for row in recent_trend]
    }


def get_party_locations_stats():
    """获取 party locations 统计"""
    with db_manager.get_cursor() as cur:
        # 总地点数
        cur.execute("SELECT COUNT(*) as total FROM ofac_party_locations")
        total = cur.fetchone()['total']
        
        # 按国家统计（Top 20）
        cur.execute("""
            SELECT 
                l.country_name AS country,
                COUNT(DISTINCT pl.party_id) as party_count,
                COUNT(*) as location_count
            FROM ofac_party_locations pl
            JOIN ofac_locations l ON pl.location_id = l.id
            WHERE l.country_name IS NOT NULL
            GROUP BY l.country_name
            ORDER BY party_count DESC
            LIMIT 20
        """)
        by_country = cur.fetchall()
        
        # 按地点角色统计
        cur.execute("""
            SELECT 
                role AS location_role,
                COUNT(*) as count
            FROM ofac_party_locations
            GROUP BY role
            ORDER BY count DESC
        """)
        by_role = cur.fetchall()
    
    return {
        'total': total,
        'by_country': [dict(row) for row in by_country],
        'by_role': [dict(row) for row in by_role]
    }


def get_party_relationships_stats():
    """获取 party relationships 统计"""
    with db_manager.get_cursor() as cur:
        # 总关系数
        cur.execute("SELECT COUNT(*) as total FROM ofac_party_relationships")
        total = cur.fetchone()['total']
        
        # 按关系类型统计
        cur.execute("""
            SELECT 
                relationship_type,
                COUNT(*) as count
            FROM ofac_party_relationships
            WHERE relationship_type IS NOT NULL
            GROUP BY relationship_type
            ORDER BY count DESC
        """)
        by_type = cur.fetchall()
    
    return {
        'total': total,
        'by_type': [dict(row) for row in by_type]
    }


def main():
    st.set_page_config(
        page_title="OFAC 实体统计",
        page_icon="📈",
        layout="wide"
    )
    
    st.title("📈 OFAC 实体统计仪表盘")
    render_health_banner()
    render_env_banner()
    st.markdown("聚合多数据源的实体统计与分析")
    
    try:
        # 获取统计数据（短期缓存 + 轻量重试）
        with st.spinner("加载统计数据..."):
            if 'stats_cache' not in st.session_state:
                st.session_state['stats_cache'] = {}
            cache_bucket = st.session_state['stats_cache']
            cache_key = 'parties_locations_relationships_v1'

            if cache_key in cache_bucket:
                parties_stats, locations_stats, relationships_stats = cache_bucket[cache_key]
            else:
                parties_stats = None
                locations_stats = None
                relationships_stats = None
                last_err = None
                for _ in range(3):
                    try:
                        parties_stats = get_parties_overview()
                        locations_stats = get_party_locations_stats()
                        relationships_stats = get_party_relationships_stats()
                        cache_bucket[cache_key] = (parties_stats, locations_stats, relationships_stats)
                        break
                    except Exception as e:
                        last_err = e
                        time.sleep(0.6)
                if parties_stats is None or locations_stats is None or relationships_stats is None:
                    st.warning(f"后端暂不可用，请稍后刷新。原因: {last_err}")
                    parties_stats = parties_stats or {'overview': {'total_parties': 0, 'data_sources': 0, 'list_types': 0, 'latest_update': None}, 'by_source': [], 'by_type': [], 'by_list': [], 'recent_trend': []}
                    locations_stats = locations_stats or {'total': 0, 'by_country': [], 'by_role': []}
                    relationships_stats = relationships_stats or {'total': 0, 'by_type': []}
        
        # ============================================================================
        # 第一行：核心指标卡片
        # ============================================================================
        st.markdown("---")
        st.subheader("📊 核心指标")
        
        col1, col2, col3, col4 = st.columns(4)
        
        overview = parties_stats.get('overview', {}) if parties_stats else {}
        
        with col1:
            st.metric(
                "总实体数",
                f"{overview['total_parties']:,}",
                help="所有数据源的实体总数"
            )
        
        with col2:
            st.metric(
                "数据源数量",
                f"{overview['data_sources']}",
                help="已导入的OFAC数据源数量"
            )
        
        with col3:
            st.metric(
                "关联地点",
                f"{locations_stats['total']:,}",
                help="实体关联的地点总数"
            )
        
        with col4:
            st.metric(
                "关系数量",
                f"{relationships_stats['total']:,}",
                help="实体间的关系总数"
            )
        
        # ============================================================================
        # 第二行：按数据源、类型、列表分布
        # ============================================================================
        st.markdown("---")
        st.subheader("📑 分布统计")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**按数据源分布**")
            if parties_stats['by_source']:
                df_source = pd.DataFrame(parties_stats['by_source'])
                fig_source = px.pie(
                    df_source,
                    names='data_source',
                    values='count',
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig_source.update_layout(height=300, showlegend=True)
                st.plotly_chart(fig_source, use_container_width=True)
        
        with col2:
            st.markdown("**按实体类型分布**")
            if parties_stats['by_type']:
                df_type = pd.DataFrame(parties_stats['by_type'])
                fig_type = px.bar(
                    df_type,
                    x='party_type',
                    y='count',
                    color='party_type',
                    color_discrete_sequence=px.colors.qualitative.Safe
                )
                fig_type.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig_type, use_container_width=True)
        
        with col3:
            st.markdown("**按列表类型分布**")
            if parties_stats['by_list']:
                df_list = pd.DataFrame(parties_stats['by_list'])
                fig_list = px.pie(
                    df_list,
                    names='list_type',
                    values='count',
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig_list.update_layout(height=300, showlegend=True)
                st.plotly_chart(fig_list, use_container_width=True)
        
        # ============================================================================
        # 第三行：时间趋势
        # ============================================================================
        if parties_stats['recent_trend']:
            st.markdown("---")
            st.subheader("📅 最近30天新增趋势")
            
            df_trend = pd.DataFrame(parties_stats['recent_trend'])
            fig_trend = px.line(
                df_trend,
                x='date',
                y='count',
                markers=True,
                title="每日新增实体数量"
            )
            fig_trend.update_layout(
                xaxis_title="日期",
                yaxis_title="新增数量",
                hovermode='x unified'
            )
            st.plotly_chart(fig_trend, use_container_width=True)
        
        # ============================================================================
        # 第四行：地点统计
        # ============================================================================
        st.markdown("---")
        st.subheader("🌍 地点统计")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Top 20 国家/地区**")
            if locations_stats['by_country']:
                df_country = pd.DataFrame(locations_stats['by_country'])
                fig_country = px.bar(
                    df_country.head(15),
                    x='party_count',
                    y='country',
                    orientation='h',
                    color='party_count',
                    color_continuous_scale='Blues'
                )
                fig_country.update_layout(
                    height=500,
                    xaxis_title="实体数量",
                    yaxis_title="",
                    yaxis={'categoryorder': 'total ascending'},
                    showlegend=False
                )
                st.plotly_chart(fig_country, use_container_width=True)
        
        with col2:
            st.markdown("**地点角色分布**")
            if locations_stats['by_role']:
                df_role = pd.DataFrame(locations_stats['by_role'])
                fig_role = px.pie(
                    df_role,
                    names='location_role',
                    values='count',
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Set2
                )
                fig_role.update_layout(height=500)
                st.plotly_chart(fig_role, use_container_width=True)
        
        # ============================================================================
        # 第五行：关系统计
        # ============================================================================
        if relationships_stats['total'] > 0:
            st.markdown("---")
            st.subheader("🔗 关系网络统计")
            
            if relationships_stats['by_type']:
                df_rel = pd.DataFrame(relationships_stats['by_type'])
                fig_rel = px.bar(
                    df_rel,
                    x='relationship_type',
                    y='count',
                    color='count',
                    color_continuous_scale='Viridis'
                )
                fig_rel.update_layout(
                    xaxis_title="关系类型",
                    yaxis_title="数量",
                    showlegend=False
                )
                st.plotly_chart(fig_rel, use_container_width=True)
        
        # ============================================================================
        # 详细表格
        # ============================================================================
        with st.expander("📋 详细数据表", expanded=False):
            tab1, tab2, tab3 = st.tabs(["按数据源", "按国家", "按关系类型"])
            
            with tab1:
                if parties_stats['by_source']:
                    st.dataframe(
                        pd.DataFrame(parties_stats['by_source']),
                        use_container_width=True,
                        hide_index=True
                    )
            
            with tab2:
                if locations_stats['by_country']:
                    st.dataframe(
                        pd.DataFrame(locations_stats['by_country']),
                        use_container_width=True,
                        hide_index=True
                    )
            
            with tab3:
                if relationships_stats['by_type']:
                    st.dataframe(
                        pd.DataFrame(relationships_stats['by_type']),
                        use_container_width=True,
                        hide_index=True
                    )
        
        # 刷新按钮
        st.markdown("---")
        if st.button("🔄 刷新统计", use_container_width=True):
            st.rerun()
    
    except Exception as e:
        st.error(f"加载统计数据失败: {e}")
        st.info("请确保后端服务和数据库连接正常")
    
    # 侧边栏
    with st.sidebar:
        st.markdown("### 📊 统计说明")
        st.markdown("""
        **数据来源**:
        - SDN_ENHANCED: 增强版SDN数据
        - SDN_ADVANCED: 高级版SDN数据
        - CONSOLIDATED: 综合制裁名单
        
        **实体类型**:
        - individual: 个人
        - entity: 实体/公司
        - vessel: 船舶
        - unknown: 未知
        
        **更新频率**: 根据OFAC发布频率自动更新
        """)
        
        if isinstance(overview, dict) and overview.get('latest_update'):
            st.info(f"最近更新: {overview['latest_update']}")


if __name__ == "__main__":
    main()

