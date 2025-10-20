"""
OFAC Advanced XML 解析器
解析 DistinctParties 与 ProfileRelationships，用于 ofac_parties 与 ofac_party_relationships 入库。
"""
from pathlib import Path
from typing import List, Dict, Optional
from lxml import etree
from loguru import logger


class OFACAdvancedXMLParser:
    """解析 ADVANCED_XML（Sanctions v3）结构。

    主要解析目标：
    - DistinctParties: 提取 party 基本信息（ID、名称、类型）
    - ProfileRelationships: 提取实体间关系（from_id、to_id、type）
    """

    def __init__(self, xml_path: Path):
        self.xml_path = Path(xml_path)
        self.ns = {
            'adv': 'https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML'
        }
        self._tree: Optional[etree._ElementTree] = None

    def _load(self) -> None:
        if self._tree is None:
            logger.info(f"加载 Advanced XML: {self.xml_path}")
            with open(self.xml_path, 'rb') as f:
                self._tree = etree.parse(f)

    def get_parties(self) -> List[Dict]:
        """解析 DistinctParties，返回 party 列表。
        返回字段：external_ref（DistinctParty@ID）、primary_name、party_type、data_source
        """
        self._load()
        parties: List[Dict] = []
        nodes = self._tree.xpath('//adv:DistinctParties/adv:DistinctParty', namespaces=self.ns)
        for node in nodes:
            external_ref = node.get('ID') or node.get('Id')
            # 名称字段：尝试 Name/FirstName+LastName 等组合，按常见路径降级
            name_nodes = node.xpath('.//adv:Name/adv:WholeName/text()', namespaces=self.ns)
            primary_name = (name_nodes[0].strip() if name_nodes else '').strip()
            if not primary_name:
                fn = node.xpath('.//adv:Name/adv:FirstName/text()', namespaces=self.ns)
                ln = node.xpath('.//adv:Name/adv:LastName/text()', namespaces=self.ns)
                primary_name = (f"{(fn[0] if fn else '').strip()} {(ln[0] if ln else '').strip()}").strip()
            party_type_nodes = node.xpath('.//adv:PartyType/adv:ID/text()', namespaces=self.ns)
            party_type_raw = (party_type_nodes[0].strip().lower() if party_type_nodes else 'unknown')
            party_type = 'individual' if 'individual' in party_type_raw else ('entity' if 'entity' in party_type_raw else 'unknown')
            if not primary_name:
                primary_name = f"UNKNOWN {external_ref or ''}".strip()
            # external_ref 回退：使用元素行号构造稳定占位符，避免 NULL
            if not external_ref:
                external_ref = f"AUTO-{node.sourceline}"
            parties.append({
                'external_ref': external_ref,
                'primary_name': primary_name[:500] if primary_name else f"UNKNOWN {external_ref}",
                'party_type': party_type,
                'data_source': 'SDN_ADVANCED'
            })
        logger.info(f"解析 DistinctParties 完成: {len(parties)}")
        return parties

    def get_relationships(self) -> List[Dict]:
        """解析 ProfileRelationships，返回关系列表。
        返回字段：from_external_ref, to_external_ref, from_source, to_source, relationship_type, details
        """
        self._load()
        rels: List[Dict] = []
        nodes = self._tree.xpath('//adv:ProfileRelationships/adv:ProfileRelationship', namespaces=self.ns)
        for node in nodes:
            # 关系两端引用（通常以 DistinctParty ID/Reference 表示）
            from_ids = node.xpath('.//adv:From/adv:DistinctPartyID/text()', namespaces=self.ns)
            to_ids = node.xpath('.//adv:To/adv:DistinctPartyID/text()', namespaces=self.ns)
            rel_type_nodes = node.xpath('.//adv:RelationshipType/adv:Description/text()', namespaces=self.ns)
            rel_type = (rel_type_nodes[0].strip().lower() if rel_type_nodes else None)
            if not from_ids or not to_ids:
                continue
            rels.append({
                'from_external_ref': from_ids[0].strip(),
                'to_external_ref': to_ids[0].strip(),
                'from_source': 'SDN_ADVANCED',
                'to_source': 'SDN_ADVANCED',
                'relationship_type': rel_type,
                'details': None
            })
        logger.info(f"解析 ProfileRelationships 完成: {len(rels)}")
        return rels

    def get_documents(self) -> List[Dict]:
        """解析 IDRegDocuments，返回证件/注册文件列表。
        返回字段：external_ref（DistinctPartyID）、document_type、document_number、issuing_country、doc_country_code、issuing_authority、issue_date、expiration_date
        """
        self._load()
        docs: List[Dict] = []
        nodes = self._tree.xpath('//adv:IDRegDocuments/adv:IDRegDocument', namespaces=self.ns)
        for node in nodes:
            party_ids = node.xpath('.//adv:DistinctPartyID/text()', namespaces=self.ns)
            external_ref = (party_ids[0].strip() if party_ids else None)
            if not external_ref:
                # 无法关联实体则跳过
                continue
            doc_type = self._first_text(node, './/adv:IDRegDocType/adv:Description/text()')
            number = self._first_text(node, './/adv:IDRegDocNumber/text()')
            issuing_country = self._first_text(node, './/adv:IssuingCountry/adv:Description/text()')
            country_code = self._first_text(node, './/adv:IssuingCountry/adv:ID/text()')
            issuing_auth = self._first_text(node, './/adv:IssuingAuthority/text()')
            issue_date = self._first_text(node, './/adv:IssueDate/adv:Date/text()')
            exp_date = self._first_text(node, './/adv:ExpirationDate/adv:Date/text()')
            docs.append({
                'external_ref': external_ref,
                'document_type': doc_type,
                'document_number': number,
                'issuing_country': issuing_country,
                'doc_country_code': country_code,
                'issuing_authority': issuing_auth,
                'issue_date': issue_date,
                'expiration_date': exp_date,
            })
        logger.info(f"解析 IDRegDocuments 完成: {len(docs)}")
        return docs

    def get_locations(self) -> List[Dict]:
        """解析 Locations，返回地点列表。
        返回字段：external_ref（DistinctPartyID）、country、country_code、admin1、admin2、city、postal_code、address_line、location_type
        """
        self._load()
        locs: List[Dict] = []
        nodes = self._tree.xpath('//adv:Locations/adv:Location', namespaces=self.ns)
        for node in nodes:
            party_ids = node.xpath('.//adv:DistinctPartyID/text()', namespaces=self.ns)
            external_ref = (party_ids[0].strip() if party_ids else None)
            if not external_ref:
                continue
            country = self._first_text(node, './/adv:Country/adv:Description/text()')
            country_code = self._first_text(node, './/adv:Country/adv:ISO2/text()')
            admin1 = self._first_text(node, './/adv:LocationAreaCode1/adv:Description/text()')
            admin2 = self._first_text(node, './/adv:LocationAreaCode2/adv:Description/text()')
            city = self._first_text(node, './/adv:LocationCity/text()')
            postal = self._first_text(node, './/adv:LocationPostalCode/text()')
            address = self._first_text(node, './/adv:LocationAddressLine/text()')
            loc_type = self._first_text(node, './/adv:LocationType/adv:Description/text()')
            locs.append({
                'external_ref': external_ref,
                'country': country,
                'country_code': country_code,
                'admin1': admin1,
                'admin2': admin2,
                'city': city,
                'postal_code': postal,
                'address_line': address,
                'location_type': loc_type,
            })
        logger.info(f"解析 Locations 完成: {len(locs)}")
        return locs

    def _first_text(self, node, xpath: str) -> Optional[str]:
        vals = node.xpath(xpath, namespaces=self.ns)
        if not vals:
            return None
        val = str(vals[0]).strip()
        return val or None
