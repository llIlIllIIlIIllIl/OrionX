import subprocess
from pathlib import Path
import streamlit as st
import time
from streamlit_app.utils.api_client import api_client


st.set_page_config(page_title="导入与审计", page_icon="🧰", layout="wide")
st.title("🧰 导入与审计")

scripts_dir = Path(__file__).parent.parent.parent / "scripts"
audit_dir = Path(__file__).parent.parent.parent / "docs"
logs_dir = Path(__file__).parent.parent.parent / "data" / "logs"

st.subheader("一键导入（下载→验证→解析→入库→审计）")

def show_error(msg: str, detail: str = "") -> None:
    st.error(msg)
    if detail:
        st.caption(detail)

if st.button("运行导入工作流", type="primary"):
    progress = st.progress(0)
    progress.progress(10)
    st.info("已触发后端导入任务…")
    try:
        for p in (30, 50, 70, 85):
            time.sleep(0.4)
            progress.progress(p)
        resp = api_client.run_ofac_import()
        progress.progress(100)
        st.success("导入完成，审计报告已生成。")
        st.json(resp)
    except Exception as e:
        progress.progress(100)
        show_error("执行失败", str(e))

st.divider()

st.subheader("最新审计报告预览")
latest = None
if audit_dir.exists():
    md_files = sorted(audit_dir.glob("OFAC_IMPORT_AUDIT_*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    latest = md_files[0] if md_files else None

if latest and latest.exists():
    st.caption(f"最新: {latest.name}")
    st.markdown(latest.read_text(encoding="utf-8"))
else:
    st.info("尚未生成审计报告。请先运行一次导入工作流。")

st.divider()

st.subheader("下载日志 (ofac_download_log)")

@st.cache_data(show_spinner=False)
def fetch_download_logs(limit: int = 50):
    """获取下载日志，带轻量重试与兜底。"""
    last_err = None
    for _ in range(3):
        try:
            resp = api_client.get_download_history(page=1, limit=limit)
            return resp["data"]["downloads"]
        except Exception as e:
            last_err = e
            time.sleep(0.6)
    show_error("下载日志暂不可用，请稍后刷新。", str(last_err))
    return []

logs = fetch_download_logs(100)
st.dataframe(logs, use_container_width=True, hide_index=True)


