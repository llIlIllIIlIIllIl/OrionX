"""
OFAC数据下载模块
OFAC Data Downloader Module
"""

import hashlib
import time
import json
import requests
import zipfile
from pathlib import Path
import shutil
from datetime import datetime
from typing import Optional, Dict, Tuple
from loguru import logger
from tqdm import tqdm

from backend.core.config import get_value


class OFACDownloader:
    """OFAC数据下载器"""
    
    def __init__(self):
        """初始化下载器"""
        self.data_dir = Path("data/ofac")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.timeout = get_value('ofac.download.timeout', 300)
        self.max_retries = get_value('ofac.download.max_retries', 3)
        self.chunk_size = get_value('ofac.download.chunk_size', 8192)
        self.progress_file = self.data_dir / 'download_progress.json'

    def _update_progress(self, **kwargs) -> None:
        try:
            payload = {
                'file_name': kwargs.get('file_name'),
                'downloaded': int(kwargs.get('downloaded', 0)),
                'total': int(kwargs.get('total', 0)),
                'started_at': kwargs.get('started_at'),
                'status': kwargs.get('status', 'running')
            }
            self.progress_file.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
        except Exception:
            pass

    def _finish_progress(self):
        try:
            if self.progress_file.exists():
                self.progress_file.unlink()
        except Exception:
            pass
    
    def calculate_md5(self, file_path: Path) -> str:
        """
        计算文件MD5值
        
        Args:
            file_path: 文件路径
        
        Returns:
            MD5哈希值
        """
        md5_hash = hashlib.md5()
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b""):
                md5_hash.update(chunk)
        
        return md5_hash.hexdigest()
    
    def download_file_with_retry(self, url: str, save_path: Path, retries: int = 3) -> bool:
        """
        带重试机制的文件下载
        
        Args:
            url: 下载URL
            save_path: 保存路径
            retries: 重试次数
        
        Returns:
            下载是否成功
        """
        for attempt in range(retries):
            try:
                logger.info(f"下载尝试 {attempt + 1}/{retries}: {url}")
                
                # 发送请求
                response = requests.get(
                    url,
                    stream=True,
                    timeout=(5, self.timeout),
                    headers={'User-Agent': 'OrionX/1.0', 'Accept': '*/*'},
                    proxies={"http": None, "https": None}
                )
                response.raise_for_status()
                
                # 获取文件大小
                total_size = int(response.headers.get('content-length', 0))
                
                # 下载并显示进度
                with open(save_path, 'wb') as f:
                    if total_size > 0:
                        # 使用进度条
                        with tqdm(total=total_size, unit='B', unit_scale=True, desc=save_path.name) as pbar:
                            for chunk in response.iter_content(chunk_size=self.chunk_size):
                                if chunk:
                                    f.write(chunk)
                                    pbar.update(len(chunk))
                                    self._update_progress(file_name=save_path.name, downloaded=pbar.n, total=total_size, started_at=datetime.now().isoformat(), status='running')
                    else:
                        # 无法获取大小，不显示进度
                        for chunk in response.iter_content(chunk_size=self.chunk_size):
                            if chunk:
                                f.write(chunk)
                                self._update_progress(file_name=save_path.name, downloaded=save_path.stat().st_size, total=0, started_at=datetime.now().isoformat(), status='running')
                
                file_size = save_path.stat().st_size
                logger.info(f"✅ 下载成功: {save_path} ({file_size / 1024 / 1024:.2f} MB)")
                self._finish_progress()
                return True
                
            except requests.exceptions.Timeout:
                logger.warning(f"⚠️ 下载超时 (尝试 {attempt + 1}/{retries})")
                if attempt < retries - 1:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                logger.error("❌ 下载失败: 超过最大重试次数")
                return False
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"⚠️ 网络错误: {e} (尝试 {attempt + 1}/{retries})")
                if attempt < retries - 1:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                logger.error(f"❌ 下载失败: {e}")
                return False
                
            except Exception as e:
                logger.error(f"❌ 未知错误: {e}")
                return False
        
        return False

    def download_file_with_resume(self, url: str, save_path: Path, retries: int = 3) -> bool:
        """支持断点续传的文件下载。
        
        - 使用 .part 临时文件
        - 若存在已下载部分，则带 Range 头继续
        """
        tmp_path = save_path.with_suffix(save_path.suffix + ".part")
        for attempt in range(retries):
            try:
                downloaded = tmp_path.stat().st_size if tmp_path.exists() else 0
                headers = {
                    'User-Agent': 'OrionX/1.0',
                    'Accept': '*/*'
                }
                if downloaded > 0:
                    headers['Range'] = f'bytes={downloaded}-'
                logger.info(f"断点下载尝试 {attempt+1}/{retries}: {url} (已下载 {downloaded} bytes)")
                resp = requests.get(
                    url,
                    stream=True,
                    timeout=(5, self.timeout),
                    headers=headers,
                    proxies={"http": None, "https": None}
                )
                # 416 表示本地文件已完整（或超过范围）
                if resp.status_code == 416 and tmp_path.exists():
                    logger.info("收到 416，视为已完成，提交最终文件")
                    if save_path.exists():
                        save_path.unlink()
                    tmp_path.rename(save_path)
                    return True
                # 对于 Range 请求，期望 206；部分站点仍返回 200，则从头覆盖
                if resp.status_code not in (200, 206):
                    resp.raise_for_status()
                accept_ranges = resp.headers.get('Accept-Ranges', '')
                if 'Range' in headers and 'bytes' not in accept_ranges and resp.status_code == 200:
                    # 站点不支持断点，回退全量
                    downloaded = 0
                total_size_hdr = int(resp.headers.get('content-length', 0))
                total_size = total_size_hdr + (downloaded if resp.status_code == 206 else 0)
                mode = 'ab' if resp.status_code == 206 and downloaded > 0 else 'wb'
                if mode == 'wb' and tmp_path.exists():
                    tmp_path.unlink()
                with open(tmp_path, mode) as f:
                    with tqdm(total=(total_size or None), initial=downloaded, unit='B', unit_scale=True, desc=save_path.name) as pbar:
                        for chunk in resp.iter_content(chunk_size=self.chunk_size):
                            if not chunk:
                                continue
                            f.write(chunk)
                            pbar.update(len(chunk))
                            self._update_progress(file_name=save_path.name, downloaded=pbar.n, total=(total_size or 0), started_at=datetime.now().isoformat(), status='running')
                # 下载完成，原子替换
                if save_path.exists():
                    save_path.unlink()
                tmp_path.rename(save_path)
                logger.info(f"✅ 断点下载完成: {save_path} ({save_path.stat().st_size/1024/1024:.2f} MB)")
                self._finish_progress()
                return True
            except requests.exceptions.Timeout:
                logger.warning(f"⚠️ 下载超时 (尝试 {attempt + 1}/{retries})")
                if attempt < retries - 1:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                logger.error("❌ 下载失败: 超过最大重试次数")
                return False
            except requests.exceptions.RequestException as e:
                logger.warning(f"⚠️ 网络错误: {e} (尝试 {attempt + 1}/{retries})")
                if attempt < retries - 1:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                logger.error(f"❌ 下载失败: {e}")
                return False
            except Exception as e:
                logger.error(f"❌ 未知错误: {e}")
                return False
        return False
    
    def download_sdn_enhanced(self) -> Optional[Tuple[Path, str, str]]:
        """
        下载SDN数据文件 (支持ZIP或XML)
        
        Returns:
            (文件路径, MD5值, 文件类型) 元组，失败返回None
        """
        url = get_value('ofac.data_sources.sdn_enhanced.url')
        
        if not url:
            logger.error("❌ SDN Enhanced URL未配置")
            return None
        
        logger.info(f"开始下载SDN数据: {url}")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 根据URL判断文件类型
        if url.endswith('.zip'):
            file_path = self.data_dir / f"sdn_enhanced_{timestamp}.zip"
            file_type = 'zip'
        elif url.endswith('.xml'):
            file_path = self.data_dir / f"sdn_{timestamp}.xml"
            file_type = 'xml'
        else:
            # 默认假设是zip
            file_path = self.data_dir / f"sdn_enhanced_{timestamp}.zip"
            file_type = 'zip'
        
        # 下载文件（支持断点续传）
        if not self.download_file_with_resume(url, file_path, self.max_retries):
            return None
        
        # 计算MD5
        md5_value = self.calculate_md5(file_path)
        logger.info(f"📝 MD5: {md5_value}")
        
        return (file_path, md5_value, file_type)

    def clean_old_downloads(self, keep_latest: int = 1) -> None:
        """
        清理旧的下载结果，仅保留最新的 N 份
        
        Args:
            keep_latest: 需要保留的最新文件/目录数量
        """
        try:
            # 清理目录（如 sdn_enhanced_YYYYMMDD_HHMMSS/）
            download_dirs = sorted(
                [d for d in self.data_dir.iterdir() if d.is_dir()],
                key=lambda p: p.stat().st_mtime,
                reverse=True
            )
            for old_dir in download_dirs[keep_latest:]:
                logger.info(f"🧹 删除旧目录: {old_dir}")
                shutil.rmtree(old_dir, ignore_errors=True)

            # 清理 zip 文件
            zip_files = sorted(
                [f for f in self.data_dir.glob('*.zip')],
                key=lambda p: p.stat().st_mtime,
                reverse=True
            )
            for old_zip in zip_files[keep_latest:]:
                logger.info(f"🧹 删除旧压缩包: {old_zip}")
                try:
                    old_zip.unlink(missing_ok=True)
                except TypeError:
                    # Python <3.8 无 missing_ok
                    if old_zip.exists():
                        old_zip.unlink()
        except Exception as e:
            logger.warning(f"清理旧文件时出现问题: {e}")
    
    def extract_zip(self, zip_path: Path) -> Optional[Path]:
        """
        解压ZIP文件
        
        Args:
            zip_path: ZIP文件路径
        
        Returns:
            解压后的XML文件路径
        """
        try:
            extract_dir = zip_path.parent / zip_path.stem
            extract_dir.mkdir(parents=True, exist_ok=True)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # 查找XML文件（不区分大小写）
            xml_files = list(extract_dir.glob('*.xml')) + list(extract_dir.glob('*.XML'))
            
            if not xml_files:
                logger.error("❌ 未找到XML文件")
                return None
            
            xml_path = xml_files[0]
            logger.info(f"✅ 解压成功: {xml_path.name} ({xml_path.stat().st_size / (1024*1024):.2f} MB)")
            
            return xml_path
            
        except zipfile.BadZipFile as e:
            logger.error(f"❌ ZIP文件损坏: {e}")
            return None
        except Exception as e:
            logger.error(f"❌ 解压失败: {e}")
            return None
    
    def validate_file(self, file_path: Path) -> bool:
        """
        验证文件
        
        Args:
            file_path: 文件路径
        
        Returns:
            验证是否通过
        """
        try:
            # 文件大小验证
            file_size_mb = file_path.stat().st_size / 1024 / 1024
            min_size = get_value('ofac.validation.min_file_size_mb', 5)
            
            if file_size_mb < min_size:
                logger.warning(f"⚠️ 文件过小: {file_size_mb:.2f} MB < {min_size} MB")
                return False
            
            logger.info(f"✅ 文件大小验证通过: {file_size_mb:.2f} MB")
            return True
            
        except Exception as e:
            logger.error(f"❌ 验证失败: {e}")
            return False
    
    def log_download(self, result: Dict) -> None:
        """
        记录下载日志到数据库
        
        Args:
            result: 下载结果字典
        """
        try:
            from backend.database.connection import db_manager
            
            with db_manager.get_cursor() as cur:
                cur.execute("""
                    INSERT INTO ofac_download_log (
                        file_name, file_size, file_path, 
                        download_time, record_count, md5_hash, status, error_message
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    result.get('file_name'),
                    result.get('file_size'),
                    str(result.get('file_path')),
                    result.get('download_time'),
                    result.get('record_count', 0),
                    result.get('md5'),
                    result.get('status', 'success'),
                    result.get('error_message')
                ))
            
            logger.info("✅ 下载日志已记录")
            
        except Exception as e:
            logger.error(f"❌ 记录下载日志失败: {e}")
    
    def download_and_extract(self) -> Optional[Dict]:
        """
        下载并解压OFAC数据
        
        Returns:
            包含文件信息的字典
        """
        download_time = datetime.now()
        result = {
            'download_time': download_time,
            'status': 'failed',
            'error_message': None
        }
        
        try:
            # 下载前自动清理，仅保留最新1份
            keep_latest = int(get_value('ofac.download.keep_latest', 1) or 1)
            auto_cleanup = bool(get_value('ofac.download.auto_cleanup', True))
            if auto_cleanup:
                self.clean_old_downloads(keep_latest=keep_latest)
            # 下载
            download_result = self.download_sdn_enhanced()
            if not download_result:
                result['error_message'] = "下载失败"
                self.log_download(result)
                return None
            
            file_path, md5_value, file_type = download_result
            
            # 验证
            if not self.validate_file(file_path):
                result['error_message'] = "文件验证失败"
                result['file_path'] = file_path
                result['md5'] = md5_value
                self.log_download(result)
                return None
            
            # 如果是ZIP，需要解压；如果是XML，直接使用
            if file_type == 'zip':
                xml_path = self.extract_zip(file_path)
                if not xml_path:
                    result['error_message'] = "解压失败"
                    result['file_path'] = file_path
                    result['md5'] = md5_value
                    self.log_download(result)
                    return None
                zip_path = file_path
            else:
                # 直接下载的XML文件
                xml_path = file_path
                zip_path = None
            
            # 成功
            result.update({
                'status': 'success',
                'file_name': file_path.name,
                'zip_path': zip_path,
                'xml_path': xml_path,
                'file_path': xml_path,
                'file_size': file_path.stat().st_size,
                'md5': md5_value,
                'error_message': None
            })
            
            # 记录日志
            self.log_download(result)
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 下载过程异常: {e}")
            result['error_message'] = str(e)
            self.log_download(result)
            return None


# 使用示例
if __name__ == '__main__':
    from loguru import logger
    logger.add("data/logs/ofac_download.log", rotation="10 MB")
    
    downloader = OFACDownloader()
    result = downloader.download_and_extract()
    
    if result:
        print(f"\n✅ 下载成功:")
        print(f"   ZIP: {result['zip_path']}")
        print(f"   XML: {result['xml_path']}")
        print(f"   大小: {result['file_size'] / 1024 / 1024:.2f} MB")
        print(f"   MD5: {result['md5']}")
        print(f"   状态: {result['status']}")
    else:
        print("\n❌ 下载失败，请查看日志")

