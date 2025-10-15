"""
制裁筛查引擎模块
Sanctions Screening Engine Module

实现多层匹配算法，包括精确匹配、模糊匹配、语音匹配等
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from loguru import logger

# 导入匹配算法库
from fuzzywuzzy import fuzz
from jellyfish import soundex, metaphone
import Levenshtein

# NOTE: This module can be used by backend services
from backend.database.connection import db_manager
from backend.core.config import get_value


@dataclass
class ScreeningMatch:
    """筛查匹配结果"""
    sdn_uid: int
    sdn_name: str
    sdn_type: str
    match_type: str  # exact, fuzzy, levenshtein, token, phonetic
    match_score: float  # 0-100
    risk_level: str  # critical, high, medium, low
    matched_field: str  # name, alias, id_number等
    details: Dict


class ScreeningEngine:
    """制裁筛查引擎"""
    
    def __init__(self):
        """初始化筛查引擎"""
        # 加载配置的阈值
        self.thresholds = {
            'exact': get_value('screening.matching.thresholds.exact', 100),
            'levenshtein': get_value('screening.matching.thresholds.levenshtein', 90),
            'fuzzy': get_value('screening.matching.thresholds.fuzzy', 85),
            'token': get_value('screening.matching.thresholds.token', 80),
            'phonetic': get_value('screening.matching.thresholds.phonetic', 75)
        }
        
        # 风险等级阈值
        self.risk_thresholds = {
            'critical': get_value('screening.matching.risk_thresholds.critical', 95),
            'high': get_value('screening.matching.risk_thresholds.high', 90),
            'medium': get_value('screening.matching.risk_thresholds.medium', 85),
            'low': get_value('screening.matching.risk_thresholds.low', 80)
        }
    
    def screen_name(self, name: str, dob: Optional[str] = None, 
                    nationality: Optional[str] = None) -> List[ScreeningMatch]:
        """
        姓名筛查
        
        Args:
            name: 姓名
            dob: 出生日期（可选）
            nationality: 国籍（可选）
        
        Returns:
            匹配结果列表
        """
        logger.info(f"开始筛查: {name}")
        
        matches = []
        name_clean = self._clean_name(name)
        
        try:
            with db_manager.get_duckdb_connection() as conn:
                # 1. 精确匹配
                exact_matches = self._exact_match(conn, name_clean)
                matches.extend(exact_matches)
                
                # 2. 模糊匹配（Levenshtein距离）
                if len(matches) < 5:  # 限制结果数量
                    fuzzy_matches = self._fuzzy_match(conn, name_clean)
                    matches.extend(fuzzy_matches)
                
                # 3. Token匹配
                if len(matches) < 10:
                    token_matches = self._token_match(conn, name_clean)
                    matches.extend(token_matches)
                
                # 4. 语音匹配
                if len(matches) < 15:
                    phonetic_matches = self._phonetic_match(conn, name_clean)
                    matches.extend(phonetic_matches)
            
            # 去重和排序
            matches = self._deduplicate_matches(matches)
            matches = sorted(matches, key=lambda x: x.match_score, reverse=True)
            
            # 附加信息匹配（DOB、国籍）
            if dob or nationality:
                matches = self._enrich_with_additional_info(matches, dob, nationality)
            
            logger.info(f"筛查完成，发现 {len(matches)} 个匹配")
            
            return matches[:20]  # 返回前20个最佳匹配
            
        except Exception as e:
            logger.error(f"筛查失败: {e}")
            return []
    
    def _clean_name(self, name: str) -> str:
        """清理姓名（去除特殊字符、转大写等）"""
        import re
        # 去除特殊字符，保留字母、数字、空格
        cleaned = re.sub(r'[^a-zA-Z0-9\s]', '', name)
        # 转大写
        cleaned = cleaned.upper()
        # 压缩多个空格
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        return cleaned
    
    def _exact_match(self, conn, name: str) -> List[ScreeningMatch]:
        """精确匹配"""
        matches = []
        
        # 主名称精确匹配
        results = conn.execute("""
            SELECT uid, first_name, last_name, sdn_type
            FROM ofac_sdn_entries
            WHERE UPPER(CONCAT(COALESCE(first_name, ''), ' ', last_name)) = ?
        """, (name,)).fetchall()
        
        for row in results:
            matches.append(ScreeningMatch(
                sdn_uid=row[0],
                sdn_name=f"{row[1] or ''} {row[2]}".strip(),
                sdn_type=row[3],
                match_type='exact',
                match_score=100.0,
                risk_level=self._calculate_risk_level(100.0),
                matched_field='name',
                details={'method': 'exact_name'}
            ))
        
        # 别名精确匹配
        alias_results = conn.execute("""
            SELECT s.uid, s.first_name, s.last_name, s.sdn_type, a.first_name, a.last_name
            FROM ofac_sdn_entries s
            JOIN ofac_sdn_aliases a ON s.uid = a.sdn_uid
            WHERE UPPER(CONCAT(COALESCE(a.first_name, ''), ' ', a.last_name)) = ?
        """, (name,)).fetchall()
        
        for row in alias_results:
            matches.append(ScreeningMatch(
                sdn_uid=row[0],
                sdn_name=f"{row[1] or ''} {row[2]}".strip(),
                sdn_type=row[3],
                match_type='exact',
                match_score=100.0,
                risk_level=self._calculate_risk_level(100.0),
                matched_field='alias',
                details={
                    'method': 'exact_alias',
                    'alias': f"{row[4] or ''} {row[5]}".strip()
                }
            ))
        
        return matches
    
    def _fuzzy_match(self, conn, name: str) -> List[ScreeningMatch]:
        """模糊匹配（基于Levenshtein距离）"""
        matches = []
        
        # 获取所有主名称（限制数量避免性能问题）
        results = conn.execute("""
            SELECT uid, first_name, last_name, sdn_type
            FROM ofac_sdn_entries
            LIMIT 10000
        """).fetchall()
        
        for row in results:
            sdn_name = f"{row[1] or ''} {row[2]}".strip().upper()
            
            # 计算Levenshtein距离
            distance = Levenshtein.distance(name, sdn_name)
            max_len = max(len(name), len(sdn_name))
            
            if max_len > 0:
                similarity = (1 - distance / max_len) * 100
                
                if similarity >= self.thresholds['levenshtein']:
                    matches.append(ScreeningMatch(
                        sdn_uid=row[0],
                        sdn_name=sdn_name,
                        sdn_type=row[3],
                        match_type='levenshtein',
                        match_score=round(similarity, 2),
                        risk_level=self._calculate_risk_level(similarity),
                        matched_field='name',
                        details={
                            'method': 'levenshtein',
                            'distance': distance
                        }
                    ))
        
        return matches
    
    def _token_match(self, conn, name: str) -> List[ScreeningMatch]:
        """Token匹配（基于词元相似度）"""
        matches = []
        
        # 使用fuzzywuzzy的token_sort_ratio
        results = conn.execute("""
            SELECT uid, first_name, last_name, sdn_type
            FROM ofac_sdn_entries
            LIMIT 10000
        """).fetchall()
        
        for row in results:
            sdn_name = f"{row[1] or ''} {row[2]}".strip()
            
            # Token排序比率
            score = fuzz.token_sort_ratio(name, sdn_name.upper())
            
            if score >= self.thresholds['token']:
                matches.append(ScreeningMatch(
                    sdn_uid=row[0],
                    sdn_name=sdn_name,
                    sdn_type=row[3],
                    match_type='token',
                    match_score=float(score),
                    risk_level=self._calculate_risk_level(score),
                    matched_field='name',
                    details={'method': 'token_sort'}
                ))
        
        return matches
    
    def _phonetic_match(self, conn, name: str) -> List[ScreeningMatch]:
        """语音匹配（Soundex/Metaphone）"""
        matches = []
        
        # 计算查询名称的语音编码
        name_soundex = soundex(name)
        name_metaphone = metaphone(name)
        
        results = conn.execute("""
            SELECT uid, first_name, last_name, sdn_type
            FROM ofac_sdn_entries
            LIMIT 5000
        """).fetchall()
        
        for row in results:
            sdn_name = f"{row[1] or ''} {row[2]}".strip()
            
            # 计算SDN名称的语音编码
            sdn_soundex = soundex(sdn_name)
            sdn_metaphone = metaphone(sdn_name)
            
            # 语音编码匹配
            if name_soundex == sdn_soundex or name_metaphone == sdn_metaphone:
                # 使用模糊匹配计算相似度得分
                score = fuzz.ratio(name, sdn_name.upper())
                
                if score >= self.thresholds['phonetic']:
                    matches.append(ScreeningMatch(
                        sdn_uid=row[0],
                        sdn_name=sdn_name,
                        sdn_type=row[3],
                        match_type='phonetic',
                        match_score=float(score),
                        risk_level=self._calculate_risk_level(score),
                        matched_field='name',
                        details={
                            'method': 'phonetic',
                            'soundex_match': name_soundex == sdn_soundex,
                            'metaphone_match': name_metaphone == sdn_metaphone
                        }
                    ))
        
        return matches
    
    def _calculate_risk_level(self, score: float) -> str:
        """根据分数计算风险等级"""
        if score >= self.risk_thresholds['critical']:
            return 'critical'
        elif score >= self.risk_thresholds['high']:
            return 'high'
        elif score >= self.risk_thresholds['medium']:
            return 'medium'
        elif score >= self.risk_thresholds['low']:
            return 'low'
        else:
            return 'very_low'
    
    def _deduplicate_matches(self, matches: List[ScreeningMatch]) -> List[ScreeningMatch]:
        """去重匹配结果（保留最高分）"""
        seen = {}
        unique_matches = []
        
        for match in matches:
            if match.sdn_uid not in seen or match.match_score > seen[match.sdn_uid].match_score:
                seen[match.sdn_uid] = match
        
        unique_matches = list(seen.values())
        return unique_matches
    
    def _enrich_with_additional_info(self, matches: List[ScreeningMatch], 
                                     dob: Optional[str], 
                                     nationality: Optional[str]) -> List[ScreeningMatch]:
        """
        使用附加信息（DOB、国籍）增强匹配结果
        """
        try:
            with db_manager.get_duckdb_connection() as conn:
                for match in matches:
                    bonus_score = 0
                    
                    # DOB匹配
                    if dob:
                        dob_result = conn.execute("""
                            SELECT COUNT(*) FROM ofac_sdn_dates_of_birth
                            WHERE sdn_uid = ? AND date_of_birth LIKE ?
                        """, (match.sdn_uid, f'%{dob}%')).fetchone()
                        
                        if dob_result and dob_result[0] > 0:
                            bonus_score += 10
                            match.details['dob_match'] = True
                    
                    # 国籍匹配
                    if nationality:
                        nat_result = conn.execute("""
                            SELECT COUNT(*) FROM ofac_sdn_nationalities
                            WHERE sdn_uid = ? AND UPPER(country) = ?
                        """, (match.sdn_uid, nationality.upper())).fetchone()
                        
                        if nat_result and nat_result[0] > 0:
                            bonus_score += 10
                            match.details['nationality_match'] = True
                    
                    # 更新分数（但不超过100）
                    match.match_score = min(100, match.match_score + bonus_score)
                    match.risk_level = self._calculate_risk_level(match.match_score)
        
        except Exception as e:
            logger.error(f"附加信息匹配失败: {e}")
        
        return matches
    
    def save_screening_result(self, customer_id: str, query: str, 
                              matches: List[ScreeningMatch]) -> None:
        """
        保存筛查结果到数据库
        
        Args:
            customer_id: 客户ID
            query: 查询字符串
            matches: 匹配结果列表
        """
        try:
            with db_manager.get_sqlite_connection() as conn:
                cursor = conn.cursor()
                
                # 插入筛查记录
                cursor.execute("""
                    INSERT INTO screening_results 
                    (customer_id, screening_type, match_found, match_score, risk_level, screening_date, screened_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    customer_id,
                    'name_screening',
                    len(matches) > 0,
                    max([m.match_score for m in matches]) if matches else 0,
                    matches[0].risk_level if matches else 'low',
                    datetime.now(),
                    'system'
                ))
                
                screening_id = cursor.lastrowid
                
                # 插入匹配详情
                for match in matches[:10]:  # 只保存前10个
                    cursor.execute("""
                        INSERT INTO ofac_screening_matches
                        (screening_id, sdn_uid, match_type, match_score, risk_level, matched_field)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        screening_id,
                        match.sdn_uid,
                        match.match_type,
                        match.match_score,
                        match.risk_level,
                        match.matched_field
                    ))
                
                conn.commit()
                logger.info(f"✅ 筛查结果已保存: {screening_id}")
        
        except Exception as e:
            logger.error(f"❌ 保存筛查结果失败: {e}")


# 使用示例
if __name__ == '__main__':
    from loguru import logger
    logger.add("data/logs/screening_engine.log", rotation="10 MB")
    
    engine = ScreeningEngine()
    
    # 测试筛查
    test_names = [
        "VLADIMIR PUTIN",
        "KIM JONG UN",
        "BASHAR AL-ASSAD"
    ]
    
    for name in test_names:
        print(f"\n{'='*60}")
        print(f"筛查: {name}")
        print('='*60)
        
        matches = engine.screen_name(name)
        
        if matches:
            print(f"\n发现 {len(matches)} 个匹配:")
            for i, match in enumerate(matches[:5], 1):
                print(f"\n{i}. {match.sdn_name}")
                print(f"   UID: {match.sdn_uid}")
                print(f"   类型: {match.sdn_type}")
                print(f"   匹配方式: {match.match_type}")
                print(f"   相似度: {match.match_score}%")
                print(f"   风险等级: {match.risk_level}")
                print(f"   匹配字段: {match.matched_field}")
        else:
            print("\n未发现匹配")

