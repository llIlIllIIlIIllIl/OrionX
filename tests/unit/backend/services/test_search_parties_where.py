"""
OfacService.search_parties 参数化 WHERE 组合测试（无数据库依赖，利用假游标）
"""
from types import SimpleNamespace
from contextlib import contextmanager
from typing import List, Any, Tuple

from backend.services.ofac_service import OfacService


class FakeCursor:
    def __init__(self):
        self.queries: List[str] = []
        self.params: List[Tuple[Any, ...]] = []
        self._fetch_queue: List[Any] = []

    def queue_fetchone(self, value: Any):
        self._fetch_queue.append(('one', value))

    def queue_fetchall(self, value: Any):
        self._fetch_queue.append(('all', value))

    def execute(self, query: str, params: tuple = ()):  # noqa: D401
        self.queries.append(query)
        self.params.append(tuple(params) if params is not None else tuple())

    def fetchone(self):
        kind, value = self._fetch_queue.pop(0)
        assert kind == 'one'
        return value

    def fetchall(self):
        kind, value = self._fetch_queue.pop(0)
        assert kind == 'all'
        return value


class FakeDBManager:
    def __init__(self, cursor: FakeCursor):
        self._cursor = cursor

    @contextmanager
    def get_cursor(self):
        yield self._cursor


def test_search_parties_param_order():
    cur = FakeCursor()
    # 返回总数与一条记录
    cur.queue_fetchone({'total': 1})
    cur.queue_fetchall([
        {
            'id': 1, 'party_type': 'entity', 'primary_name': 'ALPHA',
            'data_source': 'SDN_ENHANCED', 'list_type': 'SDN', 'external_ref': 'R1',
            'publication_date': None, 'rank': 0.99
        }
    ])

    svc = OfacService()
    svc.db = FakeDBManager(cur)

    req = SimpleNamespace(
        query='ALPHA', data_source='SDN_ENHANCED', list_type='SDN', party_type='entity', limit=10, offset=0
    )

    import asyncio
    result = asyncio.get_event_loop().run_until_complete(svc.search_parties(req))

    # 验证
    assert result.total == 1
    # 第一次执行 count，用到的参数应为 [query] + 可选过滤
    # 第二次查询 list，用到的参数应为 [query] + 可选过滤 + [limit, offset]
    # 总体执行两次
    assert len(cur.params) == 2
    # 第一次参数
    p1 = list(cur.params[0])
    assert 'ALPHA' in p1  # plainto_tsquery 参数
    # 第二次参数
    p2 = list(cur.params[1])
    assert p2[0] == 'ALPHA'
    assert p2[-2:] == [10, 0]
