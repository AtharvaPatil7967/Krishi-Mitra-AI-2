"""Isolated official mandi approval, staging and publication."""
from alembic import op

revision = '0003'
down_revision = '0002'
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        CREATE SCHEMA official_mandi;
        REVOKE ALL ON SCHEMA official_mandi FROM PUBLIC;

        CREATE TABLE official_mandi.policies (
            id text PRIMARY KEY CHECK (id ~ '^[0-9a-f]{64}$'),
            source_id uuid NOT NULL REFERENCES public.sources(id),
            resource_id uuid NOT NULL CHECK (resource_id = '9ef84268-d588-465a-a308-a864a43d0070'),
            version text NOT NULL CHECK (length(version) BETWEEN 1 AND 80),
            unit text NOT NULL CHECK (unit IN ('INR_PER_QUINTAL','INR_PER_KG')),
            source_url text NOT NULL CHECK (source_url =
                'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070'),
            attribution text NOT NULL CHECK (btrim(attribution) <> ''),
            license_url text NOT NULL CHECK (license_url = 'https://www.data.gov.in/Godl'),
            evidence jsonb NOT NULL CHECK (jsonb_typeof(evidence) = 'object'
                AND evidence ?& ARRAY['reviewer','rights_evidence','unit_evidence','access_evidence']
                AND evidence->'retain_raw' = 'true'::jsonb),
            freshness_days smallint CHECK (freshness_days BETWEEN 0 AND 365),
            approved_at timestamptz NOT NULL DEFAULT now(),
            revoked_at timestamptz CHECK (revoked_at >= approved_at),
            UNIQUE (resource_id,version),
            UNIQUE (id,unit)
        );
        CREATE TABLE official_mandi.series (
            id uuid PRIMARY KEY,
            policy_id text NOT NULL REFERENCES official_mandi.policies(id),
            state text NOT NULL CHECK (btrim(state) <> ''),
            district text NOT NULL CHECK (btrim(district) <> ''),
            market text NOT NULL CHECK (btrim(market) <> ''),
            commodity text NOT NULL CHECK (btrim(commodity) <> ''),
            variety text NOT NULL CHECK (btrim(variety) <> ''),
            grade text NOT NULL CHECK (btrim(grade) <> ''),
            approved_at timestamptz NOT NULL DEFAULT now(),
            revoked_at timestamptz CHECK (revoked_at >= approved_at),
            UNIQUE (policy_id,state,district,market,commodity,variety,grade),
            UNIQUE (id,policy_id)
        );
        CREATE TABLE official_mandi.collections (
            id text PRIMARY KEY CHECK (id ~ '^[0-9a-f]{64}$'),
            policy_id text NOT NULL REFERENCES official_mandi.policies(id),
            status text NOT NULL CHECK (status = 'complete'),
            recorded_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE (id,policy_id)
        );
        CREATE TABLE official_mandi.receipts (
            id text PRIMARY KEY CHECK (id ~ '^[0-9a-f]{64}$'),
            collection_id text NOT NULL,
            policy_id text NOT NULL,
            response_sha256 text NOT NULL CHECK (response_sha256 ~ '^[0-9a-f]{64}$'),
            byte_length integer NOT NULL CHECK (byte_length BETWEEN 1 AND 524288),
            retrieved_at timestamptz NOT NULL,
            metadata jsonb NOT NULL CHECK (jsonb_typeof(metadata)='object'),
            FOREIGN KEY (collection_id,policy_id) REFERENCES official_mandi.collections(id,policy_id),
            UNIQUE (id,policy_id),
            UNIQUE (collection_id,id)
        );
        CREATE TABLE official_mandi.revisions (
            id uuid PRIMARY KEY,
            policy_id text NOT NULL,
            series_id uuid NOT NULL,
            receipt_id text NOT NULL,
            observed_on date NOT NULL,
            unit text NOT NULL,
            minimum numeric(18,4) NOT NULL,
            modal numeric(18,4) NOT NULL,
            maximum numeric(18,4) NOT NULL CHECK (maximum <= 1000000),
            provider_published_at timestamptz,
            predecessor uuid,
            recorded_at timestamptz NOT NULL DEFAULT now(),
            CHECK (minimum > 0 AND minimum <= modal AND modal <= maximum),
            CHECK (predecessor IS NULL OR id <> predecessor),
            FOREIGN KEY (policy_id,unit) REFERENCES official_mandi.policies(id,unit),
            FOREIGN KEY (series_id,policy_id) REFERENCES official_mandi.series(id,policy_id),
            FOREIGN KEY (receipt_id,policy_id) REFERENCES official_mandi.receipts(id,policy_id),
            UNIQUE (id,series_id,observed_on),
            FOREIGN KEY (predecessor,series_id,observed_on)
                REFERENCES official_mandi.revisions(id,series_id,observed_on),
            UNIQUE (series_id,observed_on,receipt_id),
            UNIQUE (predecessor)
        );
        CREATE UNIQUE INDEX revisions_one_root ON official_mandi.revisions(series_id,observed_on)
            WHERE predecessor IS NULL;
        CREATE INDEX revisions_series_date ON official_mandi.revisions(series_id,observed_on DESC);

        CREATE TABLE official_mandi.publications (
            revision_id uuid PRIMARY KEY REFERENCES official_mandi.revisions(id),
            id uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
            published_at timestamptz NOT NULL DEFAULT now(),
            published_by name NOT NULL DEFAULT session_user
        );

        CREATE FUNCTION official_mandi.check_revocation() RETURNS trigger
        LANGUAGE plpgsql SET search_path = pg_catalog AS $$
        BEGIN
            IF OLD.revoked_at IS NOT NULL OR NEW.revoked_at IS NULL OR NEW.revoked_at > now()
            THEN RAISE EXCEPTION 'Revocation is permanent'; END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER revoke_policy_once BEFORE UPDATE OF revoked_at ON official_mandi.policies
            FOR EACH ROW EXECUTE FUNCTION official_mandi.check_revocation();
        CREATE TRIGGER revoke_series_once BEFORE UPDATE OF revoked_at ON official_mandi.series
            FOR EACH ROW EXECUTE FUNCTION official_mandi.check_revocation();

        CREATE FUNCTION official_mandi.check_revision() RETURNS trigger
        LANGUAGE plpgsql SET search_path = pg_catalog AS $$
        DECLARE received timestamptz; previous_at timestamptz;
        BEGIN
            SELECT receipt.retrieved_at INTO received
            FROM official_mandi.receipts receipt
            JOIN official_mandi.policies policy ON policy.id=receipt.policy_id
            JOIN official_mandi.series series ON series.policy_id=policy.id
            WHERE receipt.id=NEW.receipt_id AND series.id=NEW.series_id
                AND policy.revoked_at IS NULL AND series.revoked_at IS NULL
                AND receipt.retrieved_at >= greatest(policy.approved_at,series.approved_at);
            IF received IS NULL OR received > now()
                OR NEW.observed_on > (received AT TIME ZONE 'Asia/Kolkata')::date
                OR (NEW.provider_published_at IS NOT NULL AND
                    (NEW.provider_published_at > received OR
                     (NEW.provider_published_at AT TIME ZONE 'Asia/Kolkata')::date < NEW.observed_on))
            THEN RAISE EXCEPTION 'Revision lacks active approval or valid receipt time'; END IF;
            IF NEW.predecessor IS NOT NULL THEN
                SELECT r.retrieved_at INTO previous_at
                FROM official_mandi.revisions older
                JOIN official_mandi.receipts r ON r.id=older.receipt_id
                WHERE older.id=NEW.predecessor;
                IF previous_at IS NULL OR received <= previous_at
                THEN RAISE EXCEPTION 'Revision requires a later receipt'; END IF;
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER official_revision_guard BEFORE INSERT ON official_mandi.revisions
            FOR EACH ROW EXECUTE FUNCTION official_mandi.check_revision();

        CREATE FUNCTION official_mandi.publish_batch(wanted uuid[]) RETURNS integer
        LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
        DECLARE matched integer; inserted integer;
        BEGIN
            IF wanted IS NULL OR cardinality(wanted) NOT BETWEEN 1 AND 1000
            THEN RAISE EXCEPTION 'Publication requires 1 to 1000 revision IDs'; END IF;
            PERFORM pg_advisory_xact_lock(730001);
            SELECT count(*) INTO matched
            FROM official_mandi.revisions revision
            JOIN official_mandi.policies policy ON policy.id=revision.policy_id
            JOIN official_mandi.series series ON series.id=revision.series_id
            WHERE revision.id=ANY(wanted) AND policy.revoked_at IS NULL AND series.revoked_at IS NULL
              AND (EXISTS (SELECT 1 FROM official_mandi.publications WHERE revision_id=revision.id)
                   OR NOT EXISTS (SELECT 1 FROM official_mandi.revisions WHERE predecessor=revision.id));
            IF matched <> cardinality(wanted) THEN
                RAISE EXCEPTION 'Publication batch contains missing, duplicate, superseded or unapproved revisions';
            END IF;
            INSERT INTO official_mandi.publications(revision_id,published_by)
                SELECT unnest(wanted), coalesce(nullif(current_setting('role',true),'none'),session_user)::name
                ON CONFLICT (revision_id) DO NOTHING;
            GET DIAGNOSTICS inserted = ROW_COUNT;
            RETURN inserted;
        END $$;
        REVOKE ALL ON FUNCTION official_mandi.publish_batch(uuid[]) FROM PUBLIC;

        CREATE VIEW official_mandi.latest_reported WITH (security_barrier=true) AS
        SELECT DISTINCT ON (policy.resource_id,series.state,series.district,series.market,
                            series.commodity,series.variety,series.grade)
            series.state,series.district,series.market,series.commodity,series.variety,series.grade,
            revision.minimum,revision.modal,revision.maximum,revision.unit,revision.observed_on,
            receipt.retrieved_at,policy.source_url,policy.attribution,policy.license_url,
            publication.id AS publication_id,publication.published_at,policy.freshness_days
        FROM official_mandi.publications publication
        JOIN official_mandi.revisions revision ON revision.id=publication.revision_id
        JOIN official_mandi.series series ON series.id=revision.series_id
        JOIN official_mandi.policies policy ON policy.id=revision.policy_id
        JOIN official_mandi.receipts receipt ON receipt.id=revision.receipt_id
        WHERE policy.revoked_at IS NULL AND series.revoked_at IS NULL
        ORDER BY policy.resource_id,series.state,series.district,series.market,
            series.commodity,series.variety,series.grade,revision.observed_on DESC,
            receipt.retrieved_at DESC,publication.published_at DESC,publication.id;
    """)


def downgrade():
    op.execute("""
        DROP VIEW official_mandi.latest_reported;
        DROP FUNCTION official_mandi.publish_batch(uuid[]);
        DROP TABLE official_mandi.publications,official_mandi.revisions,official_mandi.receipts,
            official_mandi.collections,official_mandi.series,official_mandi.policies;
        DROP FUNCTION official_mandi.check_revision();
        DROP FUNCTION official_mandi.check_revocation();
        DROP SCHEMA official_mandi;
    """)
