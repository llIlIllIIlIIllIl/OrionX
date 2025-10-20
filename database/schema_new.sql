-- OrionX OFAC Unified Schema (new)
SET timezone = 'UTC';

-- ============================
-- 基础：发布批次与数据源配置
-- ============================
CREATE TABLE IF NOT EXISTS ofac_publications (
    id BIGSERIAL PRIMARY KEY,
    source_name VARCHAR(50) NOT NULL CHECK (source_name IN ('SDN_ENHANCED','SDN_ADVANCED','SDN_STANDARD','CONSOLIDATED')),
    publication_date TIMESTAMPTZ NOT NULL,
    record_count INTEGER,
    file_md5 CHAR(32),
    file_size BIGINT,
    uri TEXT,
    publisher TEXT,                        -- 新增：发布机构/来源说明
    filters JSONB,                         -- 新增：发布时的筛选条件（sanctionsLists/programs 等）
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (source_name, publication_date)
);

CREATE TABLE IF NOT EXISTS ofac_data_sources (
    id BIGSERIAL PRIMARY KEY,
    source_name VARCHAR(50) UNIQUE NOT NULL,
    source_type VARCHAR(50) NOT NULL,
    source_url TEXT,
    schema_file VARCHAR(255),
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    last_updated TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- ============================
-- 统一实体层
-- ============================
CREATE TABLE IF NOT EXISTS ofac_parties (
    id BIGSERIAL PRIMARY KEY,
    party_type VARCHAR(50) NOT NULL CHECK (party_type IN ('individual','entity','vessel','unknown')),
    primary_name VARCHAR(500) NOT NULL,
    secondary_names JSONB,                 -- 新增：次要名称/别名快照（便于检索）
    data_source VARCHAR(50) NOT NULL,
    external_ref VARCHAR(100) NOT NULL,
    list_type VARCHAR(50) DEFAULT 'SDN',
    publication_id BIGINT REFERENCES ofac_publications(id),
    publication_date TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (data_source, external_ref)
);
CREATE INDEX IF NOT EXISTS idx_parties_type ON ofac_parties(party_type);
CREATE INDEX IF NOT EXISTS idx_parties_name ON ofac_parties(primary_name);
CREATE INDEX IF NOT EXISTS idx_parties_pub ON ofac_parties(publication_id);

CREATE TABLE IF NOT EXISTS ofac_party_relationships (
    id BIGSERIAL PRIMARY KEY,
    from_party_id BIGINT NOT NULL REFERENCES ofac_parties(id) ON DELETE CASCADE,
    to_party_id BIGINT NOT NULL REFERENCES ofac_parties(id) ON DELETE CASCADE,
    relationship_type VARCHAR(100),
    relationship_details JSONB,
    start_date DATE,                       -- 新增：关系起始日期
    end_date DATE,                         -- 新增：关系结束日期
    confidence VARCHAR(50),                -- 新增：关系可信度/来源标注
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_party_rel_from ON ofac_party_relationships(from_party_id);
CREATE INDEX IF NOT EXISTS idx_party_rel_to ON ofac_party_relationships(to_party_id);
CREATE INDEX IF NOT EXISTS idx_party_rel_type ON ofac_party_relationships(relationship_type);

CREATE TABLE IF NOT EXISTS ofac_locations (
    id BIGSERIAL PRIMARY KEY,
    location_name VARCHAR(500),
    country_code VARCHAR(10),
    country_name VARCHAR(255),
    region VARCHAR(255),
    admin1 VARCHAR(255),                    -- 新增：一级行政区
    admin2 VARCHAR(255),                    -- 新增：二级行政区
    postal_code VARCHAR(20),                -- 新增：邮编
    coordinates JSONB,
    data_source VARCHAR(50),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ofac_party_locations (
    id BIGSERIAL PRIMARY KEY,
    party_id BIGINT NOT NULL REFERENCES ofac_parties(id) ON DELETE CASCADE,
    location_id BIGINT NOT NULL REFERENCES ofac_locations(id) ON DELETE CASCADE,
    role VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_party_locations_party ON ofac_party_locations(party_id);
CREATE INDEX IF NOT EXISTS idx_party_locations_loc ON ofac_party_locations(location_id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_party_locations_party_loc_role
ON ofac_party_locations (party_id, location_id, (COALESCE(role, '')));

CREATE TABLE IF NOT EXISTS ofac_party_documents (
    id BIGSERIAL PRIMARY KEY,
    party_id BIGINT NOT NULL REFERENCES ofac_parties(id) ON DELETE CASCADE,
    document_type VARCHAR(100),
    document_number VARCHAR(255),
    issuing_country VARCHAR(100),
    doc_country_code VARCHAR(10),           -- 新增：证件国家代码
    issuing_authority VARCHAR(255),         -- 新增：签发机构/注册机关
    issue_date DATE,
    expiration_date DATE,
    document_details JSONB,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_docs_party ON ofac_party_documents(party_id);
CREATE INDEX IF NOT EXISTS idx_docs_number ON ofac_party_documents(document_number);
CREATE INDEX IF NOT EXISTS idx_docs_type_country ON ofac_party_documents(document_type, issuing_country);
CREATE UNIQUE INDEX IF NOT EXISTS uq_docs_party_type_number ON ofac_party_documents (party_id, document_type, (COALESCE(document_number,'')));

-- ============================
-- 参考/字典
-- ============================
CREATE TABLE IF NOT EXISTS ofac_reference_values (
    id BIGSERIAL PRIMARY KEY,
    ref_id BIGINT NOT NULL,
    type VARCHAR(255) NOT NULL,
    ref_group VARCHAR(100),                 -- 新增：参考值分组/主题
    value VARCHAR(500) NOT NULL,
    code VARCHAR(100),
    iso_code VARCHAR(10),
    advanced_xml_offset INTEGER,
    data_source VARCHAR(50) NOT NULL,
    publication_id BIGINT REFERENCES ofac_publications(id),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_refvals_type ON ofac_reference_values(type);
CREATE INDEX IF NOT EXISTS idx_refvals_ref ON ofac_reference_values(ref_id);
CREATE INDEX IF NOT EXISTS idx_refvals_pub ON ofac_reference_values(publication_id);

-- 现在创建：实体与参考值映射表（依赖 ofac_reference_values）
CREATE TABLE IF NOT EXISTS ofac_party_ref_values (
    id BIGSERIAL PRIMARY KEY,
    party_id BIGINT NOT NULL REFERENCES ofac_parties(id) ON DELETE CASCADE,
    ref_value_id BIGINT NOT NULL REFERENCES ofac_reference_values(id) ON DELETE CASCADE,
    note TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (party_id, ref_value_id)
);
CREATE INDEX IF NOT EXISTS idx_party_ref_party ON ofac_party_ref_values(party_id);
CREATE INDEX IF NOT EXISTS idx_party_ref_ref ON ofac_party_ref_values(ref_value_id);

-- ============================
-- SDN 兼容层
-- ============================
CREATE TABLE IF NOT EXISTS ofac_sdn_entries (
    uid BIGINT PRIMARY KEY,
    source_uid VARCHAR(100),                 -- 新增：原始字符串ID（兼容非常规ID）
    first_name VARCHAR(255),
    last_name VARCHAR(255) NOT NULL,
    title VARCHAR(500),
    sdn_type VARCHAR(50) NOT NULL CHECK (sdn_type IN ('individual','entity','vessel')),
    remarks TEXT,
    data_source VARCHAR(50) DEFAULT 'SDN_ENHANCED',
    list_type VARCHAR(50) DEFAULT 'SDN',
    publication_id BIGINT REFERENCES ofac_publications(id),
    publication_date TIMESTAMPTZ,
    name_tsv tsvector,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_sdn_name_type ON ofac_sdn_entries(last_name, first_name, sdn_type);
CREATE INDEX IF NOT EXISTS idx_sdn_pub ON ofac_sdn_entries(publication_id);

CREATE OR REPLACE FUNCTION ofac_sdn_entries_tsvector_update() RETURNS trigger AS $$
BEGIN
    NEW.name_tsv := to_tsvector('simple',
        COALESCE(NEW.first_name,'') || ' ' || COALESCE(NEW.last_name,'') || ' ' || COALESCE(NEW.title,'')
    );
    RETURN NEW;
END
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS trg_update_sdn_name_tsv ON ofac_sdn_entries;
CREATE TRIGGER trg_update_sdn_name_tsv
BEFORE INSERT OR UPDATE ON ofac_sdn_entries
FOR EACH ROW EXECUTE PROCEDURE ofac_sdn_entries_tsvector_update();
CREATE INDEX IF NOT EXISTS idx_sdn_name_tsv_gin ON ofac_sdn_entries USING GIN(name_tsv);

CREATE TABLE IF NOT EXISTS ofac_sdn_programs (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    program_code VARCHAR(100) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (sdn_uid, program_code)
);
CREATE INDEX IF NOT EXISTS idx_prog_sdn ON ofac_sdn_programs(sdn_uid);

CREATE TABLE IF NOT EXISTS ofac_sdn_aliases (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    alias_type VARCHAR(50),
    category VARCHAR(100),
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    full_name VARCHAR(500),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_aliases_sdn ON ofac_sdn_aliases(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_aliases_name ON ofac_sdn_aliases(last_name, first_name);

CREATE TABLE IF NOT EXISTS ofac_sdn_addresses (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    address_uid BIGINT,
    address1 VARCHAR(500),
    address2 VARCHAR(500),
    address3 VARCHAR(500),
    city VARCHAR(255),
    state_province VARCHAR(255),
    postal_code VARCHAR(50),
    country VARCHAR(100),
    full_address TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_addr_sdn ON ofac_sdn_addresses(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_addr_country ON ofac_sdn_addresses(country);

CREATE TABLE IF NOT EXISTS ofac_sdn_ids (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    id_uid BIGINT,
    id_type VARCHAR(100),
    id_number VARCHAR(255),
    id_country VARCHAR(100),
    issue_date DATE,
    expiration_date DATE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_ids_sdn ON ofac_sdn_ids(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_ids_number ON ofac_sdn_ids(id_number);

CREATE TABLE IF NOT EXISTS ofac_sdn_nationalities (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    nationality_uid BIGINT,
    country VARCHAR(100) NOT NULL,
    main_entry BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_nat_sdn ON ofac_sdn_nationalities(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_nat_country ON ofac_sdn_nationalities(country);

CREATE TABLE IF NOT EXISTS ofac_sdn_citizenships (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    citizenship_uid BIGINT,
    country VARCHAR(100) NOT NULL,
    main_entry BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_cit_sdn ON ofac_sdn_citizenships(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_cit_country ON ofac_sdn_citizenships(country);

CREATE TABLE IF NOT EXISTS ofac_sdn_dates_of_birth (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    dob_uid BIGINT,
    date_of_birth DATE,
    main_entry BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_dob_sdn ON ofac_sdn_dates_of_birth(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_dob_date ON ofac_sdn_dates_of_birth(date_of_birth);

CREATE TABLE IF NOT EXISTS ofac_sdn_places_of_birth (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    pob_uid BIGINT,
    place_of_birth VARCHAR(500),
    main_entry BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_pob_sdn ON ofac_sdn_places_of_birth(sdn_uid);

CREATE TABLE IF NOT EXISTS ofac_sdn_vessel_info (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    vessel_uid BIGINT,
    vessel_type VARCHAR(100),
    vessel_flag VARCHAR(100),
    vessel_owner VARCHAR(500),
    tonnage VARCHAR(100),
    gross_registered_tonnage VARCHAR(100),
    call_sign VARCHAR(100),
    imo_number VARCHAR(50),                 -- 新增：IMO 编号
    mmsi VARCHAR(50),                       -- 新增：MMSI 编号
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_vessel_sdn ON ofac_sdn_vessel_info(sdn_uid);

-- ============================
-- 注释（新增字段补充）
-- ============================
COMMENT ON TABLE ofac_publications IS 'OFAC 发布批次元信息（来源、发布时间、记录数、文件指纹）';
COMMENT ON COLUMN ofac_publications.source_name IS '数据来源标识：SDN_ENHANCED/SDN_ADVANCED/SDN_STANDARD/CONSOLIDATED';
COMMENT ON COLUMN ofac_publications.publication_date IS '官方发布时间（批次时间戳）';
COMMENT ON COLUMN ofac_publications.record_count IS '该批次公布的记录数（用于审计核对）';
COMMENT ON COLUMN ofac_publications.file_md5 IS '原始文件MD5摘要（完整性校验）';
COMMENT ON COLUMN ofac_publications.file_size IS '原始文件大小（字节）';
COMMENT ON COLUMN ofac_publications.uri IS '该发布批次的下载链接或归档地址';
COMMENT ON COLUMN ofac_publications.publisher IS '发布机构/来源机构文本';
COMMENT ON COLUMN ofac_publications.filters IS '发布筛选参数（sanctionsLists/sanctionsPrograms 等），JSONB';

COMMENT ON TABLE ofac_data_sources IS '数据源配置（描述/开关/最近更新时间等）';
COMMENT ON COLUMN ofac_data_sources.source_name IS '数据源唯一名称（与 ofac_publications.source_name 对应）';
COMMENT ON COLUMN ofac_data_sources.source_type IS '数据源类型（如 XML/ZIP/CSV 等）';
COMMENT ON COLUMN ofac_data_sources.source_url IS '默认下载地址（可动态覆盖）';
COMMENT ON COLUMN ofac_data_sources.schema_file IS 'XSD/Schema 文件路径或标识';
COMMENT ON COLUMN ofac_data_sources.is_active IS '是否启用该数据源';

COMMENT ON TABLE ofac_parties IS '抽象实体表（Advanced/Enhanced/Standard/Consolidated 统一承载）';
COMMENT ON COLUMN ofac_parties.party_type IS '实体类型：individual/entity/vessel/unknown';
COMMENT ON COLUMN ofac_parties.primary_name IS '实体主显示名称（WholeName 或 First+Last）';
COMMENT ON COLUMN ofac_parties.secondary_names IS '次要名称/别名集合（JSONB 快照）';
COMMENT ON COLUMN ofac_parties.data_source IS '原始数据来源（与 external_ref 一起唯一）';
COMMENT ON COLUMN ofac_parties.external_ref IS '来源侧主键/引用（DistinctPartyID 或 SDN uid 等）';
COMMENT ON COLUMN ofac_parties.list_type IS '清单类型：SDN/CONSOLIDATED 等';
COMMENT ON COLUMN ofac_parties.publication_id IS '关联发布批次ID（ofac_publications.id）';
COMMENT ON COLUMN ofac_parties.publication_date IS '该实体对应的发布时间（冗余以便查询）';

COMMENT ON TABLE ofac_party_relationships IS '实体间关系（Advanced ProfileRelationships）';
COMMENT ON COLUMN ofac_party_relationships.from_party_id IS '关系源实体ID';
COMMENT ON COLUMN ofac_party_relationships.to_party_id IS '关系目标实体ID';
COMMENT ON COLUMN ofac_party_relationships.relationship_type IS '关系类型（ownership/affiliate/alias_of/…）';
COMMENT ON COLUMN ofac_party_relationships.relationship_details IS '关系附加属性（比例、期限等），JSONB';
COMMENT ON COLUMN ofac_party_relationships.start_date IS '关系起始日期';
COMMENT ON COLUMN ofac_party_relationships.end_date IS '关系结束日期';
COMMENT ON COLUMN ofac_party_relationships.confidence IS '关系可信度/来源标注';

COMMENT ON TABLE ofac_locations IS '地点字典（名称/国家/区域/坐标）';
COMMENT ON COLUMN ofac_locations.location_name IS '地点名称（城市/地区/组合字符串）';
COMMENT ON COLUMN ofac_locations.country_code IS '国家代码（ISO Alpha-2/Alpha-3）';
COMMENT ON COLUMN ofac_locations.country_name IS '国家名称';
COMMENT ON COLUMN ofac_locations.region IS '地区/行政区域';
COMMENT ON COLUMN ofac_locations.admin1 IS '一级行政区';
COMMENT ON COLUMN ofac_locations.admin2 IS '二级行政区';
COMMENT ON COLUMN ofac_locations.postal_code IS '邮政编码';
COMMENT ON COLUMN ofac_locations.coordinates IS '经纬度坐标（GeoJSON 或 [lon,lat]）';
COMMENT ON COLUMN ofac_locations.data_source IS '地点数据来源（可空）';

COMMENT ON TABLE ofac_party_locations IS '实体与地点映射（registered/residence/business 等）';
COMMENT ON COLUMN ofac_party_locations.party_id IS '实体ID（ofac_parties.id）';
COMMENT ON COLUMN ofac_party_locations.location_id IS '地点ID（ofac_locations.id）';
COMMENT ON COLUMN ofac_party_locations.role IS '地点角色（地址用途）';

COMMENT ON TABLE ofac_party_documents IS '实体证件/注册文件（Advanced IDRegDocuments）';
COMMENT ON COLUMN ofac_party_documents.party_id IS '实体ID（ofac_parties.id）';
COMMENT ON COLUMN ofac_party_documents.document_type IS '证件/注册文件类型';
COMMENT ON COLUMN ofac_party_documents.document_number IS '证件号码/注册编号';
COMMENT ON COLUMN ofac_party_documents.issuing_country IS '签发国家/注册国家';
COMMENT ON COLUMN ofac_party_documents.doc_country_code IS '证件国家代码';
COMMENT ON COLUMN ofac_party_documents.issuing_authority IS '签发机构/注册机关';
COMMENT ON COLUMN ofac_party_documents.issue_date IS '签发/注册日期';
COMMENT ON COLUMN ofac_party_documents.expiration_date IS '到期日期';
COMMENT ON COLUMN ofac_party_documents.document_details IS '原始/扩展属性，JSONB';

COMMENT ON TABLE ofac_reference_values IS '参考值字典（Enhanced/Advanced referenceValues）';
COMMENT ON COLUMN ofac_reference_values.ref_id IS '参考值唯一ID（来源侧 refId）';
COMMENT ON COLUMN ofac_reference_values.type IS '参考值类型（分类名）';
COMMENT ON COLUMN ofac_reference_values.ref_group IS '参考值分组（主题归类）';
COMMENT ON COLUMN ofac_reference_values.value IS '参考值内容';
COMMENT ON COLUMN ofac_reference_values.code IS '可选代码';
COMMENT ON COLUMN ofac_reference_values.iso_code IS 'ISO 代码（如国家/货币等）';
COMMENT ON COLUMN ofac_reference_values.advanced_xml_offset IS 'Advanced XML 偏移量（可选）';
COMMENT ON COLUMN ofac_reference_values.data_source IS '该参考值来源';
COMMENT ON COLUMN ofac_reference_values.publication_id IS '关联发布批次ID（ofac_publications.id）';

COMMENT ON TABLE ofac_party_ref_values IS '实体与参考值映射（将 referenceValues 关联到实体上）';
COMMENT ON COLUMN ofac_party_ref_values.party_id IS '实体ID（ofac_parties.id）';
COMMENT ON COLUMN ofac_party_ref_values.ref_value_id IS '参考值ID（ofac_reference_values.id）';
COMMENT ON COLUMN ofac_party_ref_values.note IS '备注/说明（可空）';

COMMENT ON TABLE ofac_sdn_entries IS 'SDN 兼容主表（保留现有查询语义）';
COMMENT ON COLUMN ofac_sdn_entries.uid IS 'SDN 唯一标识（来源侧）';
COMMENT ON COLUMN ofac_sdn_entries.source_uid IS '原始字符串ID（兼容非常规ID）';
COMMENT ON COLUMN ofac_sdn_entries.first_name IS '名（individual 适用）';
COMMENT ON COLUMN ofac_sdn_entries.last_name IS '姓/主体名称（entity 作为全称）';
COMMENT ON COLUMN ofac_sdn_entries.title IS '头衔/职务（可空）';
COMMENT ON COLUMN ofac_sdn_entries.sdn_type IS 'SDN 类型：individual/entity/vessel';
COMMENT ON COLUMN ofac_sdn_entries.remarks IS '备注（原文）';
COMMENT ON COLUMN ofac_sdn_entries.data_source IS '数据来源（默认 SDN_ENHANCED）';
COMMENT ON COLUMN ofac_sdn_entries.list_type IS '清单类型（SDN/CONSOLIDATED）';
COMMENT ON COLUMN ofac_sdn_entries.publication_id IS '关联发布批次ID（ofac_publications.id）';
COMMENT ON COLUMN ofac_sdn_entries.publication_date IS '发布日期（冗余以便查询）';
COMMENT ON COLUMN ofac_sdn_entries.name_tsv IS '名称全文索引向量（simple 配置）';

COMMENT ON TABLE ofac_sdn_programs IS 'SDN 制裁项目（一个 SDN 多个 program_code）';
COMMENT ON COLUMN ofac_sdn_programs.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_programs.program_code IS '制裁项目代码/简称';

COMMENT ON TABLE ofac_sdn_aliases IS 'SDN 别名（强/弱分类可存于 category）';
COMMENT ON COLUMN ofac_sdn_aliases.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_aliases.alias_type IS '别名类型（aka/fka/nka等）';
COMMENT ON COLUMN ofac_sdn_aliases.category IS '别名强度（strong/weak等）';
COMMENT ON COLUMN ofac_sdn_aliases.full_name IS '别名全称（预计算显示）';

COMMENT ON TABLE ofac_sdn_addresses IS 'SDN 地址明细（规范化字段+组合文本）';
COMMENT ON COLUMN ofac_sdn_addresses.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_addresses.address_uid IS '来源侧地址 UID（可空）';
COMMENT ON COLUMN ofac_sdn_addresses.full_address IS '组合后的完整地址文本';

COMMENT ON TABLE ofac_sdn_ids IS 'SDN 证件/编号信息';
COMMENT ON COLUMN ofac_sdn_ids.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_ids.id_type IS '证件/编号类型（护照/税号等）';
COMMENT ON COLUMN ofac_sdn_ids.id_number IS '证件/编号值';
COMMENT ON COLUMN ofac_sdn_ids.id_country IS '签发国家/归属国家';

COMMENT ON TABLE ofac_sdn_nationalities IS 'SDN 国籍信息';
COMMENT ON COLUMN ofac_sdn_nationalities.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_nationalities.country IS '国籍国家名';

COMMENT ON TABLE ofac_sdn_citizenships IS 'SDN 公民身份信息';
COMMENT ON COLUMN ofac_sdn_citizenships.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_citizenships.country IS '公民身份国家名';

COMMENT ON TABLE ofac_sdn_dates_of_birth IS 'SDN 出生日期';
COMMENT ON COLUMN ofac_sdn_dates_of_birth.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_dates_of_birth.date_of_birth IS '出生日期';

COMMENT ON TABLE ofac_sdn_places_of_birth IS 'SDN 出生地点';
COMMENT ON COLUMN ofac_sdn_places_of_birth.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_places_of_birth.place_of_birth IS '出生地点文本';

COMMENT ON TABLE ofac_sdn_vessel_info IS 'SDN 船舶信息';
COMMENT ON COLUMN ofac_sdn_vessel_info.sdn_uid IS 'SDN 主表 UID';
COMMENT ON COLUMN ofac_sdn_vessel_info.vessel_type IS '船舶类型';
COMMENT ON COLUMN ofac_sdn_vessel_info.vessel_flag IS '船旗国';
COMMENT ON COLUMN ofac_sdn_vessel_info.vessel_owner IS '所有人/运营者';
COMMENT ON COLUMN ofac_sdn_vessel_info.call_sign IS '呼号';
COMMENT ON COLUMN ofac_sdn_vessel_info.imo_number IS 'IMO 编号';
COMMENT ON COLUMN ofac_sdn_vessel_info.mmsi IS 'MMSI 编号';

-- ============================
-- 性能监控表
-- ============================

-- 系统性能指标表
CREATE TABLE IF NOT EXISTS performance_metrics (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL,
    cpu_percent DECIMAL(5,2) NOT NULL,
    memory_percent DECIMAL(5,2) NOT NULL,
    memory_used_mb DECIMAL(10,2) NOT NULL,
    memory_available_mb DECIMAL(10,2) NOT NULL,
    disk_usage_percent DECIMAL(5,2) NOT NULL,
    disk_free_gb DECIMAL(10,2) NOT NULL,
    active_connections INTEGER NOT NULL,
    response_time_ms DECIMAL(10,2) NOT NULL,
    requests_per_minute DECIMAL(10,2) NOT NULL,
    error_rate DECIMAL(5,2) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 数据库性能指标表
CREATE TABLE IF NOT EXISTS database_metrics (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL,
    total_connections INTEGER NOT NULL,
    active_connections INTEGER NOT NULL,
    idle_connections INTEGER NOT NULL,
    database_size_mb DECIMAL(10,2) NOT NULL,
    table_count INTEGER NOT NULL,
    index_count INTEGER NOT NULL,
    slow_queries INTEGER NOT NULL,
    deadlocks INTEGER NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 审计日志表
CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL,
    user_id VARCHAR(100),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50),
    resource_id VARCHAR(100),
    details JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_performance_metrics_timestamp ON performance_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_database_metrics_timestamp ON database_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);

-- 批量筛查表
CREATE TABLE IF NOT EXISTS batch_screening_records (
    id BIGSERIAL PRIMARY KEY,
    batch_id VARCHAR(100) UNIQUE NOT NULL,
    total_customers INTEGER NOT NULL,
    screening_config JSONB,
    include_fifty_percent_rule BOOLEAN DEFAULT TRUE,
    max_workers INTEGER DEFAULT 5,
    timeout_seconds INTEGER DEFAULT 300,
    status VARCHAR(50) DEFAULT 'processing',
    successful_screenings INTEGER DEFAULT 0,
    failed_screenings INTEGER DEFAULT 0,
    matches_found INTEGER DEFAULT 0,
    blocked_entities INTEGER DEFAULT 0,
    processing_time_seconds DECIMAL(10,2),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS batch_screening_results (
    id BIGSERIAL PRIMARY KEY,
    batch_id VARCHAR(100) NOT NULL,
    customer_index INTEGER NOT NULL,
    customer_name VARCHAR(500),
    customer_type VARCHAR(50),
    status VARCHAR(50),
    matches_found INTEGER DEFAULT 0,
    fifty_percent_blocked BOOLEAN DEFAULT FALSE,
    risk_level VARCHAR(50),
    screening_result JSONB,
    fifty_percent_result JSONB,
    processed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (batch_id) REFERENCES batch_screening_records(batch_id)
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_batch_screening_records_batch_id ON batch_screening_records(batch_id);
CREATE INDEX IF NOT EXISTS idx_batch_screening_records_status ON batch_screening_records(status);
CREATE INDEX IF NOT EXISTS idx_batch_screening_records_created_at ON batch_screening_records(created_at);
CREATE INDEX IF NOT EXISTS idx_batch_screening_results_batch_id ON batch_screening_results(batch_id);
CREATE INDEX IF NOT EXISTS idx_batch_screening_results_risk_level ON batch_screening_results(risk_level);

-- 用户认证表
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(100) PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    roles TEXT[] DEFAULT ARRAY['user'],
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS user_sessions (
    id VARCHAR(100) PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    access_token TEXT NOT NULL,
    refresh_token TEXT NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS user_permissions (
    id BIGSERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    permission VARCHAR(100) NOT NULL,
    granted_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    granted_by VARCHAR(100),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(user_id, permission)
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);
CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_expires_at ON user_sessions(expires_at);
CREATE INDEX IF NOT EXISTS idx_user_permissions_user_id ON user_permissions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_permissions_permission ON user_permissions(permission);

-- 添加表注释
COMMENT ON TABLE performance_metrics IS '系统性能监控指标';
COMMENT ON TABLE database_metrics IS '数据库性能监控指标';
COMMENT ON TABLE audit_logs IS '审计日志表';
COMMENT ON TABLE batch_screening_records IS '批量筛查记录表';
COMMENT ON TABLE batch_screening_results IS '批量筛查结果详情表';
COMMENT ON TABLE users IS '用户表';
COMMENT ON TABLE user_sessions IS '用户会话表';
COMMENT ON TABLE user_permissions IS '用户权限表';
