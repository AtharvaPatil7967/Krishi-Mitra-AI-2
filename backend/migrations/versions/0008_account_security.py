"""Add idle expiry and owner-bound account controls without granting table access."""
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE farm_state.sessions ADD COLUMN last_seen timestamptz NOT NULL DEFAULT now();
        ALTER TABLE farm_state.accounts ADD COLUMN password_changed_at timestamptz;
        ALTER TABLE farm_state.accounts ADD COLUMN deletion_requested_at timestamptz;
        CREATE OR REPLACE FUNCTION farm_state.owner() RETURNS uuid
            LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
            SELECT account_id FROM farm_state.sessions
            WHERE token_hash=nullif(current_setting('km.farm_session', true),'')
              AND expires_at>now() AND last_seen>now()-interval '30 minutes';
        $$;
        CREATE FUNCTION farm_state.touch_session() RETURNS void
            LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
            UPDATE farm_state.sessions SET last_seen=now()
            WHERE token_hash=current_setting('km.farm_session',true)
              AND expires_at>now() AND last_seen>now()-interval '30 minutes'
              AND last_seen<now()-interval '1 minute';
        $$;
        CREATE FUNCTION farm_state.login_checked(uuid,text,text,text) RETURNS boolean
            LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
        BEGIN
            PERFORM 1 FROM farm_state.accounts WHERE id=$1 AND password_hash=$2 FOR UPDATE;
            IF NOT FOUND THEN RETURN false; END IF;
            PERFORM farm_state.start_session($1,$3,$4);
            RETURN true;
        END $$;
        CREATE FUNCTION farm_state.secure_action(text,text,text) RETURNS boolean
            LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
        DECLARE who uuid := farm_state.owner();
        BEGIN
            PERFORM 1 FROM farm_state.accounts WHERE id=who AND password_hash=$2 FOR UPDATE;
            IF NOT FOUND OR farm_state.owner() IS DISTINCT FROM who THEN RETURN false; END IF;
            IF $1='password' AND $3 ~ '^scrypt-v1:[0-9a-f]{32}:[0-9a-f]{64}$' THEN
                UPDATE farm_state.accounts SET password_hash=$3,password_changed_at=now() WHERE id=who;
            ELSIF $1='request_deletion' THEN
                UPDATE farm_state.accounts SET deletion_requested_at=coalesce(deletion_requested_at,now()) WHERE id=who;
                RETURN true;
            ELSIF $1 IS DISTINCT FROM 'sign_out_all' THEN RETURN false;
            END IF;
            DELETE FROM farm_state.sessions WHERE account_id=who;
            RETURN true;
        END $$;
        CREATE FUNCTION farm_state.account_status() RETURNS TABLE(active_sessions bigint,requested_at timestamptz)
            LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
            SELECT (SELECT count(*) FROM farm_state.sessions WHERE account_id=a.id AND expires_at>now()
                    AND last_seen>now()-interval '30 minutes'), a.deletion_requested_at
            FROM farm_state.accounts a WHERE a.id=farm_state.owner();
        $$;
        REVOKE ALL ON ALL FUNCTIONS IN SCHEMA farm_state FROM PUBLIC;
    """)


def downgrade():
    op.execute("""
        LOCK TABLE farm_state.accounts IN ACCESS EXCLUSIVE MODE;
        DO $$ BEGIN
            IF EXISTS (SELECT 1 FROM farm_state.accounts WHERE password_changed_at IS NOT NULL
                       OR deletion_requested_at IS NOT NULL) THEN
                RAISE EXCEPTION 'Account security downgrade blocked by protected state';
            END IF;
        END $$;
        DROP FUNCTION farm_state.account_status(), farm_state.secure_action(text,text,text),
            farm_state.touch_session(), farm_state.login_checked(uuid,text,text,text);
        CREATE OR REPLACE FUNCTION farm_state.owner() RETURNS uuid
            LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
            SELECT account_id FROM farm_state.sessions
            WHERE token_hash=nullif(current_setting('km.farm_session', true),'') AND expires_at>now();
        $$;
        DELETE FROM farm_state.sessions WHERE last_seen<=now()-interval '30 minutes';
        ALTER TABLE farm_state.sessions DROP COLUMN last_seen;
        ALTER TABLE farm_state.accounts DROP COLUMN password_changed_at, DROP COLUMN deletion_requested_at;
    """)

