from alembic import op
import runpy
from pathlib import Path
metadata=runpy.run_path(str(Path(__file__).parent.parent / "initial_schema.py"))["metadata"]
revision="0001"
down_revision=None
branch_labels=None
depends_on=None
def upgrade(): metadata.create_all(op.get_bind())
def downgrade(): metadata.drop_all(op.get_bind())
