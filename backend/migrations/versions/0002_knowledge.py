"""Agricultural evidence, versioned passages and atomic FAISS publication."""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = depends_on = None

def upgrade():
    op.execute("""
        CREATE TABLE knowledge_documents (
            id uuid PRIMARY KEY, source_id uuid NOT NULL REFERENCES sources(id),
            catalog_key text UNIQUE NOT NULL, enabled boolean NOT NULL DEFAULT true);
        CREATE TABLE knowledge_versions (
            id uuid PRIMARY KEY, document_id uuid NOT NULL REFERENCES knowledge_documents(id) ON DELETE CASCADE,
            acquisition_id uuid NOT NULL REFERENCES acquisitions(id), metadata jsonb NOT NULL,
            current boolean NOT NULL, UNIQUE(document_id, acquisition_id));
        CREATE UNIQUE INDEX knowledge_current ON knowledge_versions(document_id) WHERE current;
        CREATE TABLE knowledge_chunks (
            id uuid PRIMARY KEY, version_id uuid NOT NULL REFERENCES knowledge_versions(id) ON DELETE CASCADE,
            heading text NOT NULL, page integer, start_pos integer NOT NULL, end_pos integer NOT NULL,
            body text NOT NULL, CHECK (start_pos >= 0 AND end_pos > start_pos));
        CREATE INDEX knowledge_version_chunks ON knowledge_chunks(version_id);
        CREATE TABLE knowledge_index (
            slot integer PRIMARY KEY CHECK(slot=1), version text NOT NULL, model text NOT NULL,
            checksum text NOT NULL, artifact bytea NOT NULL, published_at timestamptz DEFAULT now());
        CREATE TABLE knowledge_vectors (
            position integer PRIMARY KEY CHECK(position >= 0), chunk_id uuid UNIQUE NOT NULL REFERENCES knowledge_chunks(id));
        CREATE TABLE knowledge_runs (
            id uuid PRIMARY KEY, started_at timestamptz DEFAULT now(), finished_at timestamptz,
            operation text NOT NULL, status text NOT NULL, detail text);
        CREATE TABLE knowledge_evaluations (
            id uuid PRIMARY KEY, executed_at timestamptz DEFAULT now(), index_version text NOT NULL, metrics jsonb NOT NULL);
        CREATE TABLE scheme_references (
            code text PRIMARY KEY, source_id uuid NOT NULL REFERENCES sources(id), details jsonb NOT NULL);
    """)

def downgrade():
    op.execute("DROP TABLE scheme_references, knowledge_evaluations, knowledge_runs, knowledge_vectors, knowledge_index, knowledge_chunks, knowledge_versions, knowledge_documents")
