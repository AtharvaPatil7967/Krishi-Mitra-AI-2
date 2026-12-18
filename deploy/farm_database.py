"""Grant bounded farm access to a trusted application login, never an end user."""
from psycopg import sql

FARM_REVISION = "0004"


def grant_farm_runtime(db, role):
    principal = sql.Identifier(role)
    permissions = (
        "GRANT USAGE ON SCHEMA farm_state TO {}",
        "GRANT SELECT ON farm_state.profile TO {}",
        "GRANT UPDATE(display_name,language,state,district,revision,updated_at) ON farm_state.profile TO {}",
        "GRANT SELECT, INSERT ON farm_state.farms, farm_state.plots, farm_state.cycles TO {}",
        "GRANT UPDATE(name,state,district,locality,area,area_unit,archived,revision,updated_at) ON farm_state.farms TO {}",
        "GRANT UPDATE(name,soil,irrigation,notes,area,area_unit,archived,revision,updated_at) ON farm_state.plots TO {}",
        "GRANT UPDATE(crop,variety,sowing_date,expected_harvest_date,completed_on,stage,status,cultivated_area_m2,notes,revision,updated_at) ON farm_state.cycles TO {}",
        "GRANT EXECUTE ON FUNCTION farm_state.owner(), farm_state.logout(), farm_state.credential(text), farm_state.start_session(uuid,text,text), farm_state.register(uuid,text,text,text,text) TO {}",
    )
    for statement in permissions:
        db.execute(sql.SQL(statement).format(principal))

    if db.execute("SELECT to_regprocedure('farm_state.touch_session()')").fetchone()[0]:
        db.execute(sql.SQL("GRANT EXECUTE ON FUNCTION farm_state.touch_session(), farm_state.account_status(), "
                           "farm_state.login_checked(uuid,text,text,text), farm_state.secure_action(text,text,text) TO {}").format(principal))
        db.execute(sql.SQL("REVOKE EXECUTE ON FUNCTION farm_state.start_session(uuid,text,text) FROM {}").format(principal))


FINANCE_REVISION = "0005"


def prepare_restored_farm_owner(db):
    """Recreate the existing ownership boundary after a --no-owner --no-acl restore."""
    db.execute("ALTER SCHEMA farm_state OWNER TO km_mandi_migration")
    for name in ("accounts", "sessions", "farms", "plots", "cycles"):
        db.execute(sql.SQL("ALTER TABLE farm_state.{} OWNER TO km_mandi_migration").format(sql.Identifier(name)))
    db.execute("ALTER VIEW farm_state.profile OWNER TO km_mandi_migration")
    for signature in ("owner()", "logout()", "credential(text)", "start_session(uuid,text,text)",
                      "register(uuid,text,text,text,text)"):
        db.execute("ALTER FUNCTION farm_state." + signature + " OWNER TO km_mandi_migration")
    db.execute("REVOKE ALL ON ALL FUNCTIONS IN SCHEMA farm_state FROM PUBLIC")


def grant_finance_runtime(db, role):
    principal = sql.Identifier(role)
    statements = (
        "GRANT USAGE ON SCHEMA farm_finance TO {}",
        "GRANT SELECT ON farm_finance.expense_latest TO {}",
        "GRANT SELECT, INSERT ON farm_finance.budget_versions, farm_finance.expenses, farm_finance.inventory_events,"
        " farm_finance.sales, farm_finance.payments, farm_finance.payment_reversals, farm_finance.receipts TO {}",
    )
    for statement in statements:
        db.execute(sql.SQL(statement).format(principal))
