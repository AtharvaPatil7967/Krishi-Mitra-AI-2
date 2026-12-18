"""Add the owner-isolated, append-only financial ledger."""

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

TABLES = (
    "budget_versions", "inventory_events", "sales", "expenses",
    "payments", "payment_reversals", "receipts",
)

OWNER = "uuid NOT NULL DEFAULT farm_state.owner()"
CYCLE = "FOREIGN KEY (owner_id, cycle_id) REFERENCES farm_state.cycles(owner_id, id)"
SALE = "FOREIGN KEY (owner_id, cycle_id, sale_id) REFERENCES farm_finance.sales(owner_id, cycle_id, id)"
CATEGORIES = (
    "'seeds','fertilizer','crop_protection','labour','irrigation','equipment',"
    "'storage','transportation','market_charges','other','selling_other'"
)


def upgrade():
    op.execute("ALTER TABLE farm_state.cycles ADD CONSTRAINT finance_cycle_owner_id UNIQUE (owner_id, id)")
    op.execute("CREATE SCHEMA farm_finance")
    op.execute("REVOKE ALL ON SCHEMA farm_finance FROM PUBLIC")
    op.execute(f"""
        CREATE TABLE farm_finance.budget_versions (
            owner_id {OWNER}, cycle_id uuid NOT NULL, id uuid NOT NULL,
            revision integer NOT NULL CHECK (revision > 0),
            allocated_inr numeric NOT NULL CHECK (allocated_inr BETWEEN 0 AND 1000000000 AND scale(trim_scale(allocated_inr)) <= 2),
            estimated_future_inr numeric CHECK (estimated_future_inr BETWEEN 0 AND 1000000000 AND scale(trim_scale(estimated_future_inr)) <= 2),
            alert_percent smallint NOT NULL CHECK (alert_percent BETWEEN 1 AND 100),
            reason varchar(200), recorded_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (owner_id, cycle_id, revision), UNIQUE (owner_id, cycle_id, id), {CYCLE}
        );

        CREATE TABLE farm_finance.inventory_events (
            owner_id {OWNER}, cycle_id uuid NOT NULL, id uuid NOT NULL,
            kind text NOT NULL CHECK (kind IN ('harvest', 'opening', 'loss')),
            occurred_on date NOT NULL, quantity numeric NOT NULL CHECK (quantity > 0 AND quantity <= 1000000000 AND scale(trim_scale(quantity)) <= 6),
            unit text NOT NULL CHECK (unit IN ('kg','quintal')),
            damaged numeric NOT NULL CHECK (damaged BETWEEN 0 AND quantity AND scale(trim_scale(damaged)) <= 6),
            quantity_kg numeric GENERATED ALWAYS AS (quantity * CASE WHEN unit='kg' THEN 1 ELSE 100 END) STORED,
            damaged_kg numeric GENERATED ALWAYS AS (damaged * CASE WHEN unit='kg' THEN 1 ELSE 100 END) STORED,
            notes varchar(500), recorded_at timestamptz NOT NULL DEFAULT now(),
            CHECK (kind='harvest' OR damaged=0),
            PRIMARY KEY (owner_id, cycle_id, id), {CYCLE}
        );
        CREATE UNIQUE INDEX one_opening_stock ON farm_finance.inventory_events(owner_id, cycle_id)
            WHERE kind='opening';
        CREATE INDEX inventory_by_date ON farm_finance.inventory_events(owner_id, cycle_id, occurred_on DESC, id);

        CREATE TABLE farm_finance.sales (
            owner_id {OWNER}, cycle_id uuid NOT NULL, id uuid NOT NULL,
            occurred_on date NOT NULL,
            quantity numeric NOT NULL CHECK (quantity > 0 AND quantity <= 1000000000 AND scale(trim_scale(quantity)) <= 6),
            unit text NOT NULL CHECK (unit IN ('kg','quintal')),
            unit_price_inr numeric NOT NULL CHECK (unit_price_inr > 0 AND unit_price_inr <= 1000000000 AND scale(trim_scale(unit_price_inr)) <= 2),
            price_unit text NOT NULL CHECK (price_unit IN ('kg','quintal')),
            quantity_kg numeric GENERATED ALWAYS AS (quantity * CASE WHEN unit='kg' THEN 1 ELSE 100 END) STORED,
            gross_inr numeric GENERATED ALWAYS AS (
                round(CASE WHEN unit=price_unit THEN quantity * unit_price_inr
                    WHEN unit='kg' THEN quantity * unit_price_inr / 100
                    ELSE quantity * unit_price_inr * 100 END, 2)
            ) STORED,
            buyer varchar(120), notes varchar(500), recorded_at timestamptz NOT NULL DEFAULT now(),
            CHECK (gross_inr>0),
            PRIMARY KEY (owner_id, cycle_id, id), {CYCLE}
        );
        CREATE INDEX sales_by_date ON farm_finance.sales(owner_id, cycle_id, occurred_on DESC, id);

        CREATE TABLE farm_finance.expenses (
            owner_id {OWNER}, cycle_id uuid NOT NULL, id uuid NOT NULL,
            revision integer NOT NULL CHECK (revision > 0),
            action text NOT NULL CHECK (action IN ('created','corrected','reversed')),
            category text NOT NULL CHECK (category IN ({CATEGORIES})),
            amount_inr numeric NOT NULL CHECK (amount_inr > 0 AND amount_inr <= 1000000000 AND scale(trim_scale(amount_inr)) <= 2),
            occurred_on date NOT NULL, paid_on date CHECK (paid_on >= occurred_on),
            notes varchar(500), reason varchar(200), sale_id uuid,
            recorded_at timestamptz NOT NULL DEFAULT now(),
            CHECK ((revision=1 AND action='created') OR (revision>1 AND action<>'created' AND reason IS NOT NULL)),
            CHECK (sale_id IS NULL OR category IN ('storage','transportation','market_charges','selling_other')),
            PRIMARY KEY (owner_id, cycle_id, id, revision),
            {CYCLE}, {SALE}
        );
        CREATE VIEW farm_finance.expense_latest WITH (security_invoker=true) AS
            SELECT DISTINCT ON (owner_id, cycle_id, id) *
            FROM farm_finance.expenses ORDER BY owner_id, cycle_id, id, revision DESC;

        CREATE TABLE farm_finance.payments (
            owner_id {OWNER}, cycle_id uuid NOT NULL, id uuid NOT NULL, sale_id uuid NOT NULL,
            occurred_on date NOT NULL,
            amount_inr numeric NOT NULL CHECK (amount_inr > 0 AND amount_inr <= 1000000000 AND scale(trim_scale(amount_inr)) <= 2),
            notes varchar(500), recorded_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (owner_id, cycle_id, id), {SALE}
        );
        CREATE INDEX payments_by_sale ON farm_finance.payments(owner_id, cycle_id, sale_id, occurred_on DESC, id);
        CREATE TABLE farm_finance.payment_reversals (
            owner_id {OWNER}, cycle_id uuid NOT NULL, payment_id uuid NOT NULL, reason varchar(200) NOT NULL,
            recorded_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (owner_id, cycle_id, payment_id),
            FOREIGN KEY (owner_id, cycle_id, payment_id) REFERENCES farm_finance.payments(owner_id, cycle_id, id)
        );

        CREATE TABLE farm_finance.receipts (
            owner_id {OWNER}, cycle_id uuid NOT NULL, request_id uuid NOT NULL,
            fingerprint text NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{{64}}$'),
            record_id uuid NOT NULL, revision integer NOT NULL CHECK (revision > 0),
            recorded_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (owner_id, cycle_id, request_id), {CYCLE}
        );
    """)
    for table in TABLES:
        op.execute(f"ALTER TABLE farm_finance.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE farm_finance.{table} FORCE ROW LEVEL SECURITY")
        op.execute(f"""
            CREATE POLICY financial_owner ON farm_finance.{table}
            USING (owner_id = (SELECT farm_state.owner()))
            WITH CHECK (owner_id = (SELECT farm_state.owner()))
        """)


def downgrade():
    names = [f"farm_finance.{name}" for name in TABLES]
    op.execute("LOCK TABLE " + ", ".join(names) + " IN ACCESS EXCLUSIVE MODE")
    # The migration owner must see all rows while checking. A refused downgrade rolls
    # the policy change back with the rest of the transaction.
    for table in names:
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY")
    has_records = " OR ".join(f"EXISTS (SELECT 1 FROM {table})" for table in names)
    op.execute(f"""
        DO $$
        BEGIN
            IF {has_records} THEN
                RAISE EXCEPTION 'Financial downgrade blocked because ledger records exist';
            END IF;
        END $$;
    """)
    op.execute("DROP VIEW farm_finance.expense_latest")
    for table in reversed(names):
        op.execute(f"DROP TABLE {table}")
    op.execute("DROP SCHEMA farm_finance")
    op.execute("ALTER TABLE farm_state.cycles DROP CONSTRAINT finance_cycle_owner_id")
