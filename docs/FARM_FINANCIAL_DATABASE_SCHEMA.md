# Farm financial schema

Alembic revision `0005` extends `0004` with a composite owner/ID key on `farm_state.cycles` and a dedicated `farm_finance` schema. All ledger rows refer to an owner and crop cycle. Sale costs, payments and payment reversals also have composite parent keys. Every finance table uses a forced row-level policy based on the authenticated farm session.

| Table | Stored records |
|---|---|
| `budget_versions` | Append-only cycle allocation, threshold, estimated future expenses, reason and revision. |
| `expenses` | Immutable versions of a logical expense with category, amount, effective date, optional paid date, notes, change reason and optional sale reference. |
| `inventory_events` | Harvests, one explicit opening stock record, and recorded losses. Original quantities and units remain alongside generated kilograms. |
| `sales` | Actual sale date, weight and original units, manual price and price unit, generated gross, optional buyer and notes. |
| `payments` | Dated receipts against a sale. |
| `payment_reversals` | At most one audited reversal per payment. |
| `receipts` | Owner-and-cycle-scoped request UUID, command digest, returned identifier and revision. |

The `expense_latest` view uses invoker privileges and exposes the latest version for each logical expense. Reads ignore reversed records in totals. The farm runtime can select and insert within its row policies. It lacks direct UPDATE, DELETE and DDL grants on the ledger. The application validates cumulative stock and payment totals under the existing cycle row lock. Row policies and composite foreign keys enforce ownership independently of application validation.

Empty downgrade rehearsal locks the ledger, checks for records and returns to `0004`. A populated ledger causes the transaction to refuse downgrade. The migration owner's temporary row-policy change rolls back on refusal. In recovery, preserve the populated database and validate a protected restore before a separate cutover. [Execution evidence](ENHANCEMENT_F_PART2_EXECUTION_REPORT.md)
