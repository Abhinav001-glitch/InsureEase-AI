
CREATE TABLE IF NOT EXISTS insurance_products (
    id BIGSERIAL PRIMARY KEY,
    insurer VARCHAR(100) NOT NULL,
    product_name VARCHAR(200) NOT NULL,
    product_variant VARCHAR(200) NOT NULL DEFAULT 'Base',
    policy_uin VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (insurer, product_name, product_variant)
);

CREATE TABLE IF NOT EXISTS policy_features (
    id BIGSERIAL PRIMARY KEY,

    product_id BIGINT NOT NULL
        REFERENCES insurance_products(id)
        ON DELETE CASCADE,

    feature_key VARCHAR(100) NOT NULL,
    feature_name VARCHAR(200) NOT NULL,

    value_text TEXT,
    numeric_value NUMERIC(12, 2),
    unit VARCHAR(50),

    conditions JSONB DEFAULT '{}'::jsonb,

    applicability VARCHAR(30) DEFAULT 'unclear'
        CHECK (
            applicability IN (
                'base',
                'optional',
                'variant_specific',
                'conditional',
                'unclear'
            )
        ),

    source_chunk_id VARCHAR(100)
        REFERENCES document_chunks(chunk_id)
        ON DELETE SET NULL,

    source_document_type VARCHAR(100),
    source_filename VARCHAR(255),
    source_page INTEGER,

    evidence_text TEXT,

    confidence NUMERIC(4, 3)
        CHECK (
            confidence IS NULL
            OR (confidence >= 0 AND confidence <= 1)
        ),

    verification_status VARCHAR(30) DEFAULT 'pending'
        CHECK (
            verification_status IN (
                'pending',
                'verified',
                'rejected'
            )
        ),

    extraction_method VARCHAR(50) DEFAULT 'manual',

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CHECK (source_page IS NULL OR source_page > 0)
);

CREATE INDEX IF NOT EXISTS idx_policy_features_product
ON policy_features(product_id);

CREATE INDEX IF NOT EXISTS idx_policy_features_key
ON policy_features(feature_key);

CREATE INDEX IF NOT EXISTS idx_policy_features_verification
ON policy_features(verification_status);

CREATE INDEX IF NOT EXISTS idx_policy_features_conditions
ON policy_features USING GIN(conditions);

CREATE UNIQUE INDEX IF NOT EXISTS
idx_policy_features_unique_source
ON policy_features (
    product_id,
    feature_key,
    source_chunk_id
);