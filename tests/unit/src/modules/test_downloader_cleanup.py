"""
OFACDownloader 清理功能的无副作用单元测试
"""
from pathlib import Path
import shutil
from src.modules.ofac_downloader import OFACDownloader


def test_clean_old_downloads_keeps_latest(tmp_path: Path, monkeypatch):
    d = OFACDownloader()
    # 将 data_dir 指向临时目录
    d.data_dir = tmp_path

    # 创建3个模拟目录与3个zip，按时间顺序
    dirs = []
    for i in range(3):
        p = tmp_path / f"sdn_enhanced_20250101_00000{i}"
        p.mkdir()
        (tmp_path / f"sdn_enhanced_20250101_00000{i}.zip").write_text("x")
        dirs.append(p)
    
    # 调整mtime：让最后一个最新
    for idx, p in enumerate(dirs):
        # 较新的 mtime 值更大
        t = 1000 + idx
        os_utime = __import__('os').utime
        os_utime(p, (t, t))
        os_utime((tmp_path / f"sdn_enhanced_20250101_00000{idx}.zip"), (t, t))
    
    # 执行清理，保留最新1份
    d.clean_old_downloads(keep_latest=1)

    # 断言：只剩1个目录与1个zip
    remain_dirs = [p for p in tmp_path.iterdir() if p.is_dir()]
    remain_zips = list(tmp_path.glob('*.zip'))
    assert len(remain_dirs) == 1
    assert len(remain_zips) == 1
