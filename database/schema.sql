-- OrionX PostgreSQL Schema
-- 反洗钱合规管理系统数据库架构

-- 设置时区
SET timezone = 'UTC';

-- ============================================================================
-- OFAC 数据表
-- ============================================================================

-- SDN 主表
CREATE TABLE IF NOT EXISTS ofac_sdn_entries (
    uid BIGINT PRIMARY KEY,
    first_name VARCHAR(255),
    last_name VARCHAR(255) NOT NULL,
    title VARCHAR(500),
    sdn_type VARCHAR(50) NOT NULL CHECK (sdn_type IN ('individual', 'entity', 'vessel')),
    remarks TEXT,
    name_search_vector VARCHAR(500),  -- 用于全文搜索的规范化名称
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_sdn_name ON ofac_sdn_entries(last_name, first_name);
CREATE INDEX IF NOT EXISTS idx_sdn_type ON ofac_sdn_entries(sdn_type);
CREATE INDEX IF NOT EXISTS idx_sdn_search_vector ON ofac_sdn_entries USING GIN(to_tsvector('english', name_search_vector));

-- 制裁项目表
CREATE TABLE IF NOT EXISTS ofac_sdn_programs (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    program_code VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_programs_sdn_uid ON ofac_sdn_programs(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_programs_code ON ofac_sdn_programs(program_code);

-- 别名表（强别名）
CREATE TABLE IF NOT EXISTS ofac_sdn_aliases_strong (
    uid BIGINT PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    alias_type VARCHAR(50),
    category VARCHAR(100),
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    full_name VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_aliases_strong_sdn_uid ON ofac_sdn_aliases_strong(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_aliases_strong_name ON ofac_sdn_aliases_strong(last_name, first_name);

-- 别名表（弱别名）
CREATE TABLE IF NOT EXISTS ofac_sdn_aliases_weak (
    uid BIGINT PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    alias_type VARCHAR(50),
    category VARCHAR(100),
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    full_name VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_aliases_weak_sdn_uid ON ofac_sdn_aliases_weak(sdn_uid);

-- 地址表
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
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_addresses_sdn_uid ON ofac_sdn_addresses(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_addresses_country ON ofac_sdn_addresses(country);

-- 证件信息表
CREATE TABLE IF NOT EXISTS ofac_sdn_ids (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    id_uid BIGINT,
    id_type VARCHAR(100),
    id_number VARCHAR(255),
    id_country VARCHAR(100),
    issue_date DATE,
    expiration_date DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_ids_sdn_uid ON ofac_sdn_ids(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_ids_number ON ofac_sdn_ids(id_number);
CREATE INDEX IF NOT EXISTS idx_ids_type ON ofac_sdn_ids(id_type);

-- 国籍表
CREATE TABLE IF NOT EXISTS ofac_sdn_nationalities (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    nationality_uid BIGINT,
    country VARCHAR(100) NOT NULL,
    main_entry BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_nationalities_sdn_uid ON ofac_sdn_nationalities(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_nationalities_country ON ofac_sdn_nationalities(country);

-- 公民身份表
CREATE TABLE IF NOT EXISTS ofac_sdn_citizenships (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    citizenship_uid BIGINT,
    country VARCHAR(100) NOT NULL,
    main_entry BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_citizenships_sdn_uid ON ofac_sdn_citizenships(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_citizenships_country ON ofac_sdn_citizenships(country);

-- 出生日期表
CREATE TABLE IF NOT EXISTS ofac_sdn_dates_of_birth (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    dob_uid BIGINT,
    date_of_birth DATE,
    main_entry BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_dob_sdn_uid ON ofac_sdn_dates_of_birth(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_dob_date ON ofac_sdn_dates_of_birth(date_of_birth);

-- 出生地点表
CREATE TABLE IF NOT EXISTS ofac_sdn_places_of_birth (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    pob_uid BIGINT,
    place_of_birth VARCHAR(500),
    main_entry BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_pob_sdn_uid ON ofac_sdn_places_of_birth(sdn_uid);

-- 船舶信息表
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
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_vessel_sdn_uid ON ofac_sdn_vessel_info(sdn_uid);

-- 备注溢出表
CREATE TABLE IF NOT EXISTS ofac_sdn_comments (
    id BIGSERIAL PRIMARY KEY,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid) ON DELETE CASCADE,
    remarks_extended TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_comments_sdn_uid ON ofac_sdn_comments(sdn_uid);

-- 下载日志表
CREATE TABLE IF NOT EXISTS ofac_download_log (
    id BIGSERIAL PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    file_size BIGINT,
    file_path VARCHAR(500),
    download_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    record_count INTEGER,
    md5_hash VARCHAR(32),
    validation_status BOOLEAN,
    validation_errors TEXT,
    status VARCHAR(50) CHECK (status IN ('success', 'failed', 'in_progress')),
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_download_log_time ON ofac_download_log(download_time DESC);
CREATE INDEX IF NOT EXISTS idx_download_log_status ON ofac_download_log(status);

-- ============================================================================
-- 业务数据表
-- ============================================================================

-- 客户表
CREATE TABLE IF NOT EXISTS customers (
    id BIGSERIAL PRIMARY KEY,
    customer_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(500) NOT NULL,
    customer_type VARCHAR(50) CHECK (customer_type IN ('individual', 'entity', 'vessel')),
    date_of_birth DATE,
    nationality VARCHAR(100),
    id_number VARCHAR(255),
    address TEXT,
    risk_level VARCHAR(50) CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    status VARCHAR(50) DEFAULT 'active' CHECK (status IN ('active', 'suspended', 'blocked')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_customers_customer_id ON customers(customer_id);
CREATE INDEX IF NOT EXISTS idx_customers_name ON customers(name);
CREATE INDEX IF NOT EXISTS idx_customers_risk_level ON customers(risk_level);

-- 筛查结果表
CREATE TABLE IF NOT EXISTS screening_results (
    id BIGSERIAL PRIMARY KEY,
    screening_id VARCHAR(100) UNIQUE NOT NULL,
    customer_id VARCHAR(100) NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    customer_name VARCHAR(500),
    screening_type VARCHAR(100) DEFAULT 'sanctions',
    match_found BOOLEAN DEFAULT FALSE,
    match_count INTEGER DEFAULT 0,
    highest_match_score NUMERIC(5,2),
    risk_level VARCHAR(50) CHECK (risk_level IN ('CLEAR', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    screening_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    screened_by VARCHAR(255),
    reviewed BOOLEAN DEFAULT FALSE,
    reviewed_by VARCHAR(255),
    reviewed_at TIMESTAMP WITH TIME ZONE,
    false_positive BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_screening_customer_id ON screening_results(customer_id);
CREATE INDEX IF NOT EXISTS idx_screening_date ON screening_results(screening_date DESC);
CREATE INDEX IF NOT EXISTS idx_screening_risk_level ON screening_results(risk_level);
CREATE INDEX IF NOT EXISTS idx_screening_reviewed ON screening_results(reviewed);

-- 筛查匹配详情表
CREATE TABLE IF NOT EXISTS screening_matches (
    id BIGSERIAL PRIMARY KEY,
    screening_id VARCHAR(100) NOT NULL REFERENCES screening_results(screening_id) ON DELETE CASCADE,
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid),
    sdn_name VARCHAR(500),
    match_score NUMERIC(5,2) NOT NULL,
    match_type VARCHAR(100),  -- exact_name, fuzzy_name, levenshtein, token_based, phonetic
    match_details JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_matches_screening_id ON screening_matches(screening_id);
CREATE INDEX IF NOT EXISTS idx_matches_sdn_uid ON screening_matches(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_matches_score ON screening_matches(match_score DESC);

-- 50%规则检查表
CREATE TABLE IF NOT EXISTS fifty_percent_rule_checks (
    id BIGSERIAL PRIMARY KEY,
    screening_id VARCHAR(100) NOT NULL REFERENCES screening_results(screening_id) ON DELETE CASCADE,
    entity_name VARCHAR(500) NOT NULL,
    blocked_ownership_percentage NUMERIC(5,2),
    blocked_owners JSONB,
    rule_triggered BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_fifty_percent_screening_id ON fifty_percent_rule_checks(screening_id);

-- 误报管理表
CREATE TABLE IF NOT EXISTS false_positives (
    id BIGSERIAL PRIMARY KEY,
    customer_id VARCHAR(100) NOT NULL REFERENCES customers(customer_id),
    sdn_uid BIGINT NOT NULL REFERENCES ofac_sdn_entries(uid),
    reason TEXT,
    marked_by VARCHAR(255),
    marked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_false_positives_customer_id ON false_positives(customer_id);
CREATE INDEX IF NOT EXISTS idx_false_positives_sdn_uid ON false_positives(sdn_uid);
CREATE INDEX IF NOT EXISTS idx_false_positives_active ON false_positives(active);

-- 审计日志表
CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGSERIAL PRIMARY KEY,
    user_id VARCHAR(255),
    action VARCHAR(255) NOT NULL,
    resource_type VARCHAR(100),
    resource_id VARCHAR(255),
    details JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_logs(action);
CREATE INDEX IF NOT EXISTS idx_audit_created_at ON audit_logs(created_at DESC);

-- ============================================================================
-- 触发器：自动更新 updated_at
-- ============================================================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_ofac_sdn_entries_updated_at BEFORE UPDATE ON ofac_sdn_entries FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_customers_updated_at BEFORE UPDATE ON customers FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- 视图：常用查询视图
-- ============================================================================

-- SDN 完整信息视图
CREATE OR REPLACE VIEW v_sdn_full_info AS
SELECT 
    e.uid,
    e.first_name,
    e.last_name,
    e.title,
    e.sdn_type,
    e.remarks,
    ARRAY_AGG(DISTINCT p.program_code) FILTER (WHERE p.program_code IS NOT NULL) as programs,
    COUNT(DISTINCT a.id) as alias_count,
    COUNT(DISTINCT addr.id) as address_count,
    COUNT(DISTINCT i.id) as id_count,
    e.created_at,
    e.updated_at
FROM ofac_sdn_entries e
LEFT JOIN ofac_sdn_programs p ON e.uid = p.sdn_uid
LEFT JOIN ofac_sdn_aliases_strong a ON e.uid = a.sdn_uid
LEFT JOIN ofac_sdn_addresses addr ON e.uid = addr.sdn_uid
LEFT JOIN ofac_sdn_ids i ON e.uid = i.sdn_uid
GROUP BY e.uid, e.first_name, e.last_name, e.title, e.sdn_type, e.remarks, e.created_at, e.updated_at;

-- 筛查统计视图
CREATE OR REPLACE VIEW v_screening_stats AS
SELECT 
    DATE(screening_date) as screening_day,
    COUNT(*) as total_screenings,
    SUM(CASE WHEN match_found THEN 1 ELSE 0 END) as matches_found,
    SUM(CASE WHEN risk_level = 'CRITICAL' THEN 1 ELSE 0 END) as critical_risks,
    SUM(CASE WHEN risk_level = 'HIGH' THEN 1 ELSE 0 END) as high_risks,
    SUM(CASE WHEN reviewed THEN 1 ELSE 0 END) as reviewed_count
FROM screening_results
GROUP BY DATE(screening_date)
ORDER BY screening_day DESC;

-- ============================================================================
-- 初始数据
-- ============================================================================

-- 可以在这里插入初始配置数据
-- INSERT INTO ... VALUES ...

-- ============================================================================
-- 注释
-- ============================================================================

COMMENT ON TABLE ofac_sdn_entries IS 'OFAC SDN主表 - 存储特别指定国民和被封锁人员名单';
COMMENT ON TABLE ofac_sdn_programs IS 'OFAC制裁项目表 - 存储SDN条目关联的制裁项目';
COMMENT ON TABLE screening_results IS '筛查结果表 - 存储所有筛查记录及结果';
COMMENT ON TABLE screening_matches IS '筛查匹配详情表 - 存储筛查命中的具体SDN条目';
COMMENT ON TABLE fifty_percent_rule_checks IS '50%规则检查表 - 存储50%规则的检查结果';
COMMENT ON TABLE false_positives IS '误报管理表 - 管理已确认的误报记录';
COMMENT ON TABLE audit_logs IS '审计日志表 - 记录所有重要操作的审计信息';

