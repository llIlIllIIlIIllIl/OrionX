from typing import Optional, Dict, Any
import streamlit as st
import requests
from .api_client import api_client


def render_health_banner() -> None:
    """渲染后端健康状态提示条（带 localhost → 127.0.0.1 回退）。"""
    try:
        base_url = getattr(api_client, 'base_url', 'http://localhost:8000/api/v1').rstrip('/')
        health_url = f"{base_url}/health"
        fallback_url = health_url.replace('://localhost:', '://127.0.0.1:')
        # 先试主地址
        try:
            r = requests.get(health_url, timeout=1)
            if r.ok:
                j = r.json()
                if isinstance(j, dict) and j.get('status') in ('success', 'healthy'):
                    uptime = (j.get('data') or {}).get('uptime') or j.get('uptime')
                    msg = f"✅ 后端健康 | 运行时长: {uptime}" if uptime else "✅ 后端健康"
                    st.success(msg)
                    return
        except Exception:
            pass
        # 回退地址
        try:
            r2 = requests.get(fallback_url, timeout=1)
            if r2.ok:
                j2 = r2.json()
                if isinstance(j2, dict) and j2.get('status') in ('success', 'healthy'):
                    uptime = (j2.get('data') or {}).get('uptime') or j2.get('uptime')
                    msg = f"✅ 后端健康 | 运行时长: {uptime}" if uptime else "✅ 后端健康"
                    st.success(msg)
                    return
        except Exception:
            pass
        st.warning(f'健康检查读取失败: 请确认 {health_url} 或 {fallback_url} 可访问')
    except Exception as e:
        st.warning(f'健康检查读取失败: {e}')


def render_env_banner() -> None:
    """渲染 API 环境提示条，展示前端当前使用的 API 基础 URL。"""
    try:
        base_url = api_client.base_url if hasattr(api_client, 'base_url') else None
        if base_url:
            st.caption(f"API 基础URL: {base_url}")
    except Exception:
        # 忽略环境读取失败
        pass

"""
Streamlit utilities
"""

from .api_client import api_client, APIClient

__all__ = ['api_client', 'APIClient']

