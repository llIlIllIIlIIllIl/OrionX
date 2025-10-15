"""
OFAC数据下载模块
OFAC Data Downloader Module
"""

import hashlib
import requests
import zipfile
from pathlib import Path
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
                    timeout=self.timeout,
                    headers={'User-Agent': 'OrionX/1.0'}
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
                    else:
                        # 无法获取大小，不显示进度
                        for chunk in response.iter_content(chunk_size=self.chunk_size):
                            if chunk:
                                f.write(chunk)
                
                file_size = save_path.stat().st_size
                logger.info(f"✅ 下载成功: {save_path} ({file_size / 1024 / 1024:.2f} MB)")
                return True
                
            except requests.exceptions.Timeout:
                logger.warning(f"⚠️ 下载超时 (尝试 {attempt + 1}/{retries})")
                if attempt < retries - 1:
                    continue
                logger.error("❌ 下载失败: 超过最大重试次数")
                return False
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"⚠️ 网络错误: {e} (尝试 {attempt + 1}/{retries})")
                if attempt < retries - 1:
                    continue
                logger.error(f"❌ 下载失败: {e}")
                return False
                
            except Exception as e:
                logger.error(f"❌ 未知错误: {e}")
                return False
        
        return False
    
    def download_sdn_enhanced(self) -> Optional[Tuple[Path, str]]:
        """
        下载SDN_ENHANCED.ZIP
        
        Returns:
            (文件路径, MD5值) 元组，失败返回None
        """
        url = get_value('ofac.download.sdn_enhanced.url')
        
        if not url:
            logger.error("❌ SDN Enhanced URL未配置")
            return None
        
        logger.info(f"开始下载SDN Enhanced: {url}")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        zip_path = self.data_dir / f"sdn_enhanced_{timestamp}.zip"
        
        # 下载文件（带重试）
        if not self.download_file_with_retry(url, zip_path, self.max_retries):
            return None
        
        # 计算MD5
        md5_value = self.calculate_md5(zip_path)
        logger.info(f"📝 MD5: {md5_value}")
        
        return (zip_path, md5_value)
    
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
            
            # 查找XML文件
            xml_files = list(extract_dir.glob('*.xml'))
            
            if not xml_files:
                logger.error("❌ 未找到XML文件")
                return None
            
            xml_path = xml_files[0]
            logger.info(f"✅ 解压成功: {xml_path}")
            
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
            
            with db_manager.get_duckdb_connection() as conn:
                conn.execute("""
                    INSERT INTO ofac_download_log (
                        file_name, file_size, file_path, 
                        download_time, record_count, md5_hash, status, error_message
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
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
            # 下载
            download_result = self.download_sdn_enhanced()
            if not download_result:
                result['error_message'] = "下载失败"
                self.log_download(result)
                return None
            
            zip_path, md5_value = download_result
            
            # 验证
            if not self.validate_file(zip_path):
                result['error_message'] = "文件验证失败"
                result['file_path'] = zip_path
                result['md5'] = md5_value
                self.log_download(result)
                return None
            
            # 解压
            xml_path = self.extract_zip(zip_path)
            if not xml_path:
                result['error_message'] = "解压失败"
                result['file_path'] = zip_path
                result['md5'] = md5_value
                self.log_download(result)
                return None
            
            # 成功
            result.update({
                'status': 'success',
                'file_name': zip_path.name,
                'zip_path': zip_path,
                'xml_path': xml_path,
                'file_path': xml_path,
                'file_size': zip_path.stat().st_size,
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

