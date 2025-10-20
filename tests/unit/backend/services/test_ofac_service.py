"""
OfacService 单元测试（无数据库依赖，使用假游标）
"""
from types import SimpleNamespace
from contextlib import contextmanager
from typing import List, Any, Tuple

import pytest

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
        assert self._fetch_queue, "fetch queue empty"
        kind, value = self._fetch_queue.pop(0)
        assert kind == 'one'
        return value

    def fetchall(self):
        assert self._fetch_queue, "fetch queue empty"
        kind, value = self._fetch_queue.pop(0)
        assert kind == 'all'
        return value


class FakeDBManager:
    def __init__(self, cursor: FakeCursor):
        self._cursor = cursor

    @contextmanager
    def get_cursor(self):
        yield self._cursor


def test_get_overview_basic(monkeypatch):
    import asyncio
    cur = FakeCursor()
    # COUNT(*): return dict-like or tuple; service handles both
    cur.queue_fetchone({'count': 2})
    # LIST rows: return list of tuples to exercise tuple branch
    cur.queue_fetchall([
        (1, 'Alice', 'individual', 0, 0, '{SDGT}'),
        (2, 'Bob', 'entity', 1, 2, '{NPWMD}')
    ])

    fake_db = FakeDBManager(cur)
    svc = OfacService()
    svc.db = fake_db  # inject fake db manager

    result = asyncio.get_event_loop().run_until_complete(svc.get_overview(page=1, limit=2, keyword='a', sdn_type='individual'))

    assert result.total == 2
    assert result.page == 1 and result.limit == 2
    assert len(result.items) == 2
    assert result.items[0].uid == 1
    # 确认执行了两次查询（count 与 list）
    assert len(cur.queries) == 2
    # 参数应包含 keyword 与 sdn_type
    flat_params = [p for call in cur.params for p in call]
    assert any('%a%' in str(x).lower() for x in flat_params)
    assert 'individual' in flat_params


def test_search_parties_basic(monkeypatch):
    import asyncio
    cur = FakeCursor()
    # count(*): return one dict
    cur.queue_fetchone({'total': 1})
    # list: return list of dicts to exercise dict path
    cur.queue_fetchall([
        {
            'id': 10,
            'party_type': 'entity',
            'primary_name': 'ACME INC',
            'data_source': 'SDN_ENHANCED',
            'list_type': 'SDN',
            'external_ref': 'X1',
            'publication_date': None,
            'rank': 0.9,
        }
    ])

    fake_db = FakeDBManager(cur)
    svc = OfacService()
    svc.db = fake_db

    req = SimpleNamespace(
        query='ACME',
        data_source=None,
        list_type=None,
        party_type=None,
        limit=20,
        offset=0,
    )

    result = asyncio.get_event_loop().run_until_complete(svc.search_parties(req))

    assert result.total == 1
    assert result.limit == 20 and result.offset == 0
    assert len(result.items) == 1
    assert result.items[0].id == 10
    # 至少执行两次（count + list）
    assert len(cur.queries) >= 2
