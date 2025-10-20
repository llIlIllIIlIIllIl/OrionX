#!/usr/bin/env python3
"""
Parties 全文搜索 API 测试脚本
演示如何使用全文索引搜索 OFAC 实体
"""

import requests
import json
from typing import Optional

# API 基础地址
API_BASE_URL = "http://localhost:8000"


def search_parties(
    query: str,
    data_source: Optional[str] = None,
    list_type: Optional[str] = None,
    party_type: Optional[str] = None,
    limit: int = 20,
    offset: int = 0
):
    """
    搜索 parties
    
    Args:
        query: 搜索关键词
        data_source: 数据源过滤 (SDN_ENHANCED/SDN_ADVANCED/CONSOLIDATED)
        list_type: 列表类型过滤 (SDN/CONSOLIDATED)
        party_type: 实体类型过滤 (individual/entity/vessel)
        limit: 返回结果数量
        offset: 结果偏移量
    """
    url = f"{API_BASE_URL}/ofac/parties/search"
    
    payload = {
        "query": query,
        "limit": limit,
        "offset": offset
    }
    
    if data_source:
        payload["data_source"] = data_source
    if list_type:
        payload["list_type"] = list_type
    if party_type:
        payload["party_type"] = party_type
    
    print(f"\n{'='*80}")
    print(f"搜索请求: {query}")
    print(f"过滤条件: source={data_source}, list_type={list_type}, party_type={party_type}")
    print(f"{'='*80}\n")
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        data = result.get('data', {})
        
        print(f"状态: {result.get('status')}")
        print(f"消息: {result.get('message')}")
        print(f"总结果数: {data.get('total')}")
        print(f"返回条数: {len(data.get('items', []))}\n")
        
        items = data.get('items', [])
        for idx, item in enumerate(items[:10], 1):  # 只显示前10条
            print(f"{idx}. {item['primary_name']}")
            print(f"   ID: {item['id']}")
            print(f"   类型: {item['party_type']}")
            print(f"   数据源: {item['data_source']}")
            print(f"   列表: {item['list_type']}")
            print(f"   相关性: {item.get('rank', 'N/A')}")
            print()
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None


def get_party_detail(party_id: int):
    """
    获取 party 详情
    
    Args:
        party_id: Party ID
    """
    url = f"{API_BASE_URL}/ofac/parties/{party_id}"
    
    print(f"\n{'='*80}")
    print(f"获取 Party 详情: ID={party_id}")
    print(f"{'='*80}\n")
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        result = response.json()
        data = result.get('data', {})
        
        party = data.get('party', {})
        locations = data.get('locations', [])
        documents = data.get('documents', [])
        relationships = data.get('relationships', {})
        
        print("基本信息:")
        print(f"  名称: {party.get('primary_name')}")
        print(f"  类型: {party.get('party_type')}")
        print(f"  数据源: {party.get('data_source')}")
        print(f"  列表: {party.get('list_type')}")
        print(f"  外部引用: {party.get('external_ref')}")
        print(f"  发布日期: {party.get('publication_date')}")
        
        if locations:
            print(f"\n关联地点 ({len(locations)} 条):")
            for loc in locations[:5]:
                print(f"  - {loc.get('city', '')}, {loc.get('country', '')} ({loc.get('location_role', '')})")
        
        if documents:
            print(f"\n关联证件 ({len(documents)} 条):")
            for doc in documents[:5]:
                print(f"  - {doc.get('document_type', '')}: {doc.get('document_number', '')}")
        
        rel_from = relationships.get('from', [])
        rel_to = relationships.get('to', [])
        
        if rel_from:
            print(f"\n关系 - 源方 ({len(rel_from)} 条):")
            for rel in rel_from[:5]:
                print(f"  - {rel.get('relationship_type', '')} -> {rel.get('target_name', '')}")
        
        if rel_to:
            print(f"\n关系 - 目标方 ({len(rel_to)} 条):")
            for rel in rel_to[:5]:
                print(f"  - {rel.get('source_name', '')} -> {rel.get('relationship_type', '')}")
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None


if __name__ == "__main__":
    print("=" * 80)
    print("OFAC Parties 全文搜索 API 测试")
    print("=" * 80)
    
    # 测试1: 基础搜索
    print("\n[测试1] 基础搜索: 'Putin'")
    result1 = search_parties("Putin")
    
    # 测试2: 带数据源过滤
    print("\n[测试2] 搜索 'Bank' 并过滤 SDN_ENHANCED 数据源")
    result2 = search_parties("Bank", data_source="SDN_ENHANCED", limit=10)
    
    # 测试3: 带实体类型过滤
    print("\n[测试3] 搜索 'Company' 并过滤 entity 类型")
    result3 = search_parties("Company", party_type="entity", limit=10)
    
    # 测试4: 获取详情
    if result1 and result1.get('data', {}).get('items'):
        first_party_id = result1['data']['items'][0]['id']
        print(f"\n[测试4] 获取第一个搜索结果的详情 (ID={first_party_id})")
        result4 = get_party_detail(first_party_id)
    
    print("\n" + "=" * 80)
    print("测试完成")
    print("=" * 80)

