"""Store private, explicitly selected crop damage evidence."""
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE farm_environment.damage_events (
            owner_id uuid NOT NULL DEFAULT farm_state.owner(),
            cycle_id uuid NOT NULL,
            id uuid NOT NULL,
            request_id uuid NOT NULL,
            details jsonb NOT NULL CHECK (jsonb_typeof(details)='object'),
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (owner_id,cycle_id,id), UNIQUE(owner_id,request_id),
            FOREIGN KEY(owner_id,cycle_id) REFERENCES farm_state.cycles(owner_id,id)
        );
        ALTER TABLE farm_environment.damage_events ENABLE ROW LEVEL SECURITY;
        ALTER TABLE farm_environment.damage_events FORCE ROW LEVEL SECURITY;
        CREATE POLICY private_events ON farm_environment.damage_events
          USING (owner_id=farm_state.owner()) WITH CHECK (owner_id=farm_state.owner());
    """)


def downgrade():
    op.execute("""
        LOCK TABLE farm_environment.damage_events IN ACCESS EXCLUSIVE MODE;
        ALTER TABLE farm_environment.damage_events NO FORCE ROW LEVEL SECURITY;
        DO $$ BEGIN
          IF EXISTS (SELECT FROM farm_environment.damage_events) THEN
            RAISE EXCEPTION 'Damage evidence downgrade blocked: preserve farmer records first';
          END IF;
        END $$;
        DROP TABLE farm_environment.damage_events;
    """)

