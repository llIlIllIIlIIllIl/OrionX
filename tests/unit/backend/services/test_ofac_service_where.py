"""
OfacService._build_overview_where 单元测试
"""
from backend.services.ofac_service import OfacService


def norm(sql: str) -> str:
    return ' '.join(sql.split())


def test_where_none():
    svc = OfacService()
    where_sql, params = svc._build_overview_where(None, None, None, None)
    assert where_sql == ""
    assert params == []


def test_where_keyword_only():
    svc = OfacService()
    where_sql, params = svc._build_overview_where("bank", None, None, None)
    assert norm(where_sql) == "WHERE LOWER(full_name) LIKE LOWER(%s)"
    assert params == ["%bank%"]


def test_where_type_and_program():
    svc = OfacService()
    where_sql, params = svc._build_overview_where(None, "entity", "SDGT", None)
    assert norm(where_sql) == "WHERE sdn_type = %s AND programs ILIKE %s"
    assert params == ["entity", "%SDGT%"]


def test_where_with_country_all():
    svc = OfacService()
    where_sql, params = svc._build_overview_where("a", "individual", "NPWMD", "CN")
    assert "WHERE" in where_sql
    # 四个条件都应出现并按实现顺序拼接
    assert "LOWER(full_name) LIKE LOWER(%s)" in where_sql
    assert "sdn_type = %s" in where_sql
    assert "programs ILIKE %s" in where_sql
    assert "EXISTS (SELECT 1 FROM ofac_sdn_addresses ad WHERE ad.sdn_uid = v.uid AND ad.country = %s)" in where_sql
    assert params == ["%a%", "individual", "%NPWMD%", "CN"]
