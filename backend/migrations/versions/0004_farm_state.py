"""Private farmer accounts and owner-scoped farm state."""
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE SCHEMA farm_state;
        REVOKE ALL ON SCHEMA farm_state FROM PUBLIC;
        CREATE TABLE farm_state.accounts (
            id uuid PRIMARY KEY, username text NOT NULL UNIQUE CHECK (username ~ '^[a-z0-9][a-z0-9._-]{2,39}$'),
            password_hash text NOT NULL, display_name text NOT NULL CHECK (length(display_name) BETWEEN 1 AND 80),
            language text NOT NULL DEFAULT 'en' CHECK (language IN ('en','hi','mr')),
            state varchar(80), district varchar(80), revision integer NOT NULL DEFAULT 1 CHECK (revision >= 1),
            created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now()
        );
        CREATE TABLE farm_state.sessions (
            token_hash text PRIMARY KEY CHECK (token_hash ~ '^[0-9a-f]{64}$'),
            account_id uuid NOT NULL REFERENCES farm_state.accounts(id) ON DELETE CASCADE,
            expires_at timestamptz NOT NULL
        );
        CREATE INDEX farm_session_account ON farm_state.sessions(account_id, expires_at);
        CREATE INDEX farm_session_expiry ON farm_state.sessions(expires_at);

        CREATE FUNCTION farm_state.register(uuid,text,text,text,text) RETURNS void
            LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
            INSERT INTO farm_state.accounts(id,username,password_hash,display_name,language)
            VALUES ($1,$2,$3,$4,$5) ON CONFLICT(username) DO NOTHING;
        $$;
        CREATE FUNCTION farm_state.credential(text) RETURNS TABLE(id uuid,password_hash text)
            LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
            SELECT a.id,a.password_hash FROM farm_state.accounts a WHERE a.username=$1;
        $$;
        CREATE FUNCTION farm_state.start_session(uuid,text,text) RETURNS void
            LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
        BEGIN
            PERFORM 1 FROM farm_state.accounts WHERE id=$1 FOR UPDATE;
            DELETE FROM farm_state.sessions WHERE expires_at <= now()
                OR (account_id=$1 AND token_hash=$3);
            DELETE FROM farm_state.sessions WHERE token_hash IN (
                SELECT s.token_hash FROM farm_state.sessions s WHERE s.account_id=$1
                ORDER BY expires_at DESC, token_hash OFFSET 7
            );
            INSERT INTO farm_state.sessions VALUES ($2,$1,now()+interval '8 hours');
        END $$;
        CREATE FUNCTION farm_state.owner() RETURNS uuid
            LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
            SELECT account_id FROM farm_state.sessions
                WHERE token_hash=nullif(current_setting('km.farm_session', true),'') AND expires_at>now();
        $$;
        CREATE FUNCTION farm_state.logout() RETURNS void
            LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
            DELETE FROM farm_state.sessions WHERE token_hash=nullif(current_setting('km.farm_session', true),'');
        $$;
        CREATE VIEW farm_state.profile WITH (security_barrier=true) AS
            SELECT id, username, display_name, language, state, district, revision, created_at, updated_at
            FROM farm_state.accounts WHERE id=farm_state.owner()
            WITH LOCAL CHECK OPTION;

        CREATE TABLE farm_state.farms (
            id uuid PRIMARY KEY, owner_id uuid NOT NULL DEFAULT farm_state.owner() REFERENCES farm_state.accounts(id),
            name varchar(100) NOT NULL CHECK(length(trim(name))>0),
            state varchar(80), district varchar(80), locality varchar(80),
            area numeric NOT NULL CHECK(area>0 AND area<=1000000000 AND scale(area)<=6),
            area_unit text NOT NULL CHECK(area_unit IN ('ha','acre','m2')),
            area_m2 numeric GENERATED ALWAYS AS (
                area * CASE area_unit WHEN 'ha' THEN 10000 WHEN 'acre' THEN 4046.8564224 ELSE 1 END
            ) STORED,
            archived boolean NOT NULL DEFAULT false, revision integer NOT NULL DEFAULT 1 CHECK(revision>=1),
            created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE(owner_id,id)
        );
        CREATE UNIQUE INDEX farm_live_name ON farm_state.farms(owner_id,lower(name)) WHERE NOT archived;
        CREATE TABLE farm_state.plots (
            id uuid PRIMARY KEY, owner_id uuid NOT NULL DEFAULT farm_state.owner(), farm_id uuid NOT NULL,
            name varchar(100) NOT NULL CHECK(length(trim(name))>0), soil varchar(120), irrigation varchar(80), notes varchar(500),
            area numeric NOT NULL CHECK(area>0 AND area<=1000000000 AND scale(area)<=6),
            area_unit text NOT NULL CHECK(area_unit IN ('ha','acre','m2')),
            area_m2 numeric GENERATED ALWAYS AS (
                area * CASE area_unit WHEN 'ha' THEN 10000 WHEN 'acre' THEN 4046.8564224 ELSE 1 END
            ) STORED,
            archived boolean NOT NULL DEFAULT false, revision integer NOT NULL DEFAULT 1 CHECK(revision>=1),
            created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(),
            FOREIGN KEY(owner_id,farm_id) REFERENCES farm_state.farms(owner_id,id),
            UNIQUE(owner_id,id)
        );
        CREATE INDEX farm_plot_parent ON farm_state.plots(owner_id,farm_id);
        CREATE UNIQUE INDEX plot_live_name ON farm_state.plots(owner_id,farm_id,lower(name)) WHERE NOT archived;
        CREATE TABLE farm_state.cycles (
            id uuid PRIMARY KEY, owner_id uuid NOT NULL DEFAULT farm_state.owner(), plot_id uuid NOT NULL,
            crop text NOT NULL CHECK(crop IN ('tomato','potato','onion','cabbage','brinjal')),
            variety varchar(80), sowing_date date NOT NULL,
            expected_harvest_date date CHECK(expected_harvest_date>=sowing_date),
            completed_on date CHECK(completed_on>=sowing_date),
            stage text NOT NULL CHECK(stage IN ('unknown','sown','seedling','vegetative','flowering','fruiting','harvest')),
            status text NOT NULL CHECK(status IN ('planned','active','completed','archived')),
            cultivated_area_m2 numeric CHECK(cultivated_area_m2>0 AND cultivated_area_m2<=10000000000000 AND scale(cultivated_area_m2)<=6),
            notes varchar(500), revision integer NOT NULL DEFAULT 1 CHECK(revision>=1),
            created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(),
            FOREIGN KEY(owner_id,plot_id) REFERENCES farm_state.plots(owner_id,id),
            CHECK(status<>'completed' OR completed_on IS NOT NULL)
        );
        CREATE INDEX farm_cycle_parent ON farm_state.cycles(owner_id,plot_id);
        CREATE UNIQUE INDEX plot_one_current_cycle ON farm_state.cycles(owner_id,plot_id)
            WHERE status IN ('planned','active');

        REVOKE ALL ON ALL FUNCTIONS IN SCHEMA farm_state FROM PUBLIC;
    """)
    for table in ("farms", "plots", "cycles"):
        op.execute(f"ALTER TABLE farm_state.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE farm_state.{table} FORCE ROW LEVEL SECURITY")
        op.execute(f"""CREATE POLICY owned ON farm_state.{table}
            USING (owner_id=(SELECT farm_state.owner()))
            WITH CHECK (owner_id=(SELECT farm_state.owner()))""")


def downgrade():
    # Lock writers before checking. Populated environments require an authorized export and restore plan.
    op.execute("""
        LOCK TABLE farm_state.accounts, farm_state.sessions, farm_state.farms,
            farm_state.plots, farm_state.cycles IN ACCESS EXCLUSIVE MODE;
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM farm_state.accounts) THEN
                RAISE EXCEPTION 'Farm downgrade blocked because farmer records exist';
            END IF;
        END $$;
        DROP VIEW farm_state.profile;
        DROP TABLE farm_state.cycles, farm_state.plots, farm_state.farms;
        DROP FUNCTION farm_state.logout(), farm_state.owner(), farm_state.start_session(uuid,text,text),
            farm_state.credential(text), farm_state.register(uuid,text,text,text,text);
        DROP TABLE farm_state.sessions, farm_state.accounts;
        DROP SCHEMA farm_state;
    """)
