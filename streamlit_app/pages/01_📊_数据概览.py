import math
import csv
import io
import time
from typing import Optional, List, Dict
import streamlit as st
from streamlit_app.utils.api_client import api_client


@st.cache_data(show_spinner=False)
def fetch_overview(page: int, limit: int, keyword: Optional[str], sdn_type: Optional[str], program: Optional[str], country: Optional[str]):
    """获取概览，带轻量重试与兜底，避免后端冷启动瞬时 503 导致页面崩溃。"""
    last_err: Optional[Exception] = None
    for attempt in range(3):
        try:
            resp = api_client.get_overview(
                page=page,
                limit=limit,
                keyword=keyword or None,
                sdn_type=None if sdn_type == "全部" else sdn_type,
                program=program or None,
                country=country or None,
            )
            return resp["data"]
        except Exception as e:
            last_err = e
            # 短暂等待后再重试
            time.sleep(0.6)
    # 兜底：返回空数据结构，页面可继续渲染，并提示用户
    st.warning(f"后端暂不可用，请稍后刷新重试。原因: {last_err}")
    return {"total": 0, "page": page, "limit": limit, "items": []}


st.set_page_config(page_title="OFAC 数据概览", page_icon="📊", layout="wide")
st.title("📊 OFAC 数据概览")

with st.sidebar:
    st.subheader("筛选条件")
    keyword = st.text_input("关键词（名称）", "")
    sdn_type = st.selectbox("类型", ["全部", "entity", "individual"], index=0)
    program = st.text_input("制裁项目（模糊）", "")
    country = st.text_input("国家（精确）", "")
    page_size = st.selectbox("每页条数", [20, 50, 100, 200], index=1)

data = fetch_overview(page=1, limit=page_size, keyword=keyword, sdn_type=sdn_type, program=program, country=country)
total = data["total"]
st.caption(f"共 {total} 条符合条件的记录")

# 分页
page_num = st.session_state.get("overview_page", 1)
col_p1, col_p2, col_p3 = st.columns([1, 1, 6])
with col_p1:
    if st.button("上一页", disabled=page_num <= 1):
        page_num = max(1, page_num - 1)
with col_p2:
    if st.button("下一页", disabled=page_num >= max(1, math.ceil(total / page_size))):
        page_num = min(max(1, math.ceil(total / page_size)), page_num + 1)
st.session_state["overview_page"] = page_num

data = fetch_overview(page=page_num, limit=page_size, keyword=keyword, sdn_type=sdn_type, program=program, country=country)
rows = [
    {
        "uid": item["uid"],
        "full_name": item["full_name"],
        "sdn_type": item["sdn_type"],
        "alias_count": item["alias_count"],
        "address_count": item["address_count"],
        "programs": item["programs"],
    }
    for item in data["items"]
]

st.dataframe(rows, use_container_width=True, hide_index=True)

# 导出当前页 CSV（Python 3.9 兼容类型）
def to_csv(data: List[Dict]) -> bytes:
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(data[0].keys()) if data else [])
    writer.writeheader()
    for r in data:
        writer.writerow(r)
    return output.getvalue().encode("utf-8")

st.download_button(
    label="导出当前页 CSV",
    data=to_csv(rows),
    file_name=f"ofac_overview_p{page_num}.csv",
    mime="text/csv",
    disabled=(len(rows) == 0),
)


