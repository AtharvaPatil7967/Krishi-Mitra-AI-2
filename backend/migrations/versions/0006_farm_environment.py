"""Add bounded private irrigation and crop-observation histories."""
from alembic import op

revision="0006"
down_revision="0005"
branch_labels=None
depends_on=None

COMMON="""
    owner_id uuid NOT NULL DEFAULT farm_state.owner(),
    cycle_id uuid NOT NULL,
    id uuid NOT NULL,
    request_id uuid NOT NULL,
    request_hash varchar(64) NOT NULL,
    revision integer NOT NULL DEFAULT 1 CHECK (revision BETWEEN 1 AND 1000000),
    archived boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    correction_reason varchar(200),
    PRIMARY KEY (owner_id,cycle_id,id),
    UNIQUE (owner_id,request_id),
    FOREIGN KEY (owner_id,cycle_id) REFERENCES farm_state.cycles(owner_id,id)
"""


def upgrade():
    op.execute("CREATE SCHEMA farm_environment")
    op.execute("REVOKE ALL ON SCHEMA farm_environment FROM PUBLIC")
    op.execute(f"""
        CREATE TABLE farm_environment.irrigation (
            occurred_on date NOT NULL,
            amount numeric NOT NULL CHECK (amount>0 AND amount<=1000000000 AND scale(trim_scale(amount))<=6),
            unit text NOT NULL CHECK (unit IN ('litre','m3')),
            litres numeric GENERATED ALWAYS AS (amount * CASE WHEN unit='m3' THEN 1000 ELSE 1 END) STORED,
            method text NOT NULL CHECK (method IN ('drip','sprinkler','surface','manual','other')),
            duration_minutes int CHECK (duration_minutes BETWEEN 1 AND 1440),
            observed_rainfall_mm numeric CHECK (observed_rainfall_mm BETWEEN 0 AND 10000),
            cost_inr numeric CHECK (cost_inr BETWEEN 0 AND 1000000000), notes varchar(500),
            {COMMON}
        );
        CREATE TABLE farm_environment.observations (
            observed_on date NOT NULL,
            condition text NOT NULL CHECK (condition IN ('no_visible_concern','visible_change','uncertain')),
            symptoms varchar(500), notes varchar(500), follow_up_on date CHECK (follow_up_on>=observed_on),
            follows_id uuid, plant_tag varchar(60),
            photo bytea CHECK (octet_length(photo) BETWEEN 1 AND 1048576),
            {COMMON},
            FOREIGN KEY (owner_id,cycle_id,follows_id) REFERENCES farm_environment.observations(owner_id,cycle_id,id)
        );
        CREATE INDEX irrigation_timeline ON farm_environment.irrigation(owner_id,cycle_id,occurred_on DESC,id);
        CREATE INDEX observation_timeline ON farm_environment.observations(owner_id,cycle_id,observed_on DESC,id);
    """)
    for table in ("irrigation","observations"):
        op.execute(f"ALTER TABLE farm_environment.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE farm_environment.{table} FORCE ROW LEVEL SECURITY")
        op.execute(f"""CREATE POLICY owner_records ON farm_environment.{table}
            USING (owner_id=farm_state.owner()) WITH CHECK (owner_id=farm_state.owner())""")


def downgrade():
    op.execute("LOCK TABLE farm_environment.irrigation, farm_environment.observations IN ACCESS EXCLUSIVE MODE")
    for table in ("irrigation","observations"):
        op.execute(f"ALTER TABLE farm_environment.{table} NO FORCE ROW LEVEL SECURITY")
    op.execute("""
        DO $$
        BEGIN
          IF EXISTS (SELECT 1 FROM farm_environment.irrigation)
             OR EXISTS (SELECT 1 FROM farm_environment.observations) THEN
            RAISE EXCEPTION 'Environmental downgrade blocked: preserve farmer records first';
          END IF;
        END $$;
    """)
    op.execute("DROP TABLE farm_environment.observations, farm_environment.irrigation")
    op.execute("DROP SCHEMA farm_environment")
