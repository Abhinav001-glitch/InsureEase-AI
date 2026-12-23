
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS document_chunks (
    id BIGSERIAL PRIMARY KEY,
    chunk_id VARCHAR(100) UNIQUE NOT NULL,

    insurer VARCHAR(100) NOT NULL,
    product VARCHAR(200) NOT NULL,
    document_type VARCHAR(100) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    page_number INTEGER NOT NULL,

    chunk_text TEXT NOT NULL,
    embedding VECTOR(384) NOT NULL,

    metadata JSONB DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT valid_page_number CHECK (page_number > 0)
);

-- Filter documents by insurer
CREATE INDEX IF NOT EXISTS idx_document_chunks_insurer
ON document_chunks (insurer);

-- Filter documents by product
CREATE INDEX IF NOT EXISTS idx_document_chunks_product
ON document_chunks (product);

-- Filter by document type
CREATE INDEX IF NOT EXISTS idx_document_chunks_document_type
ON document_chunks (document_type);

-- Vector similarity search
CREATE INDEX IF NOT EXISTS idx_document_chunks_embedding
ON document_chunks
USING hnsw (embedding vector_cosine_ops);
