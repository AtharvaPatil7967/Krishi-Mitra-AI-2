# Supabase setup · DEP.2

The owner authorized one synthetic-only Free staging project subject to capacity. No paid add-ons, existing project changes, private transfers or public deployment. The dashboard and project list still require authentication.

## Provisioning gate

1. Sign in at the [Supabase dashboard](https://supabase.com/dashboard) or connect the Supabase plugin. Check every organization for a duplicate name and confirm the intended organization with its owner. Verify available capacity in the account. The [Free allowance](https://supabase.com/docs/guides/platform/billing-on-supabase) spans organizations. A general allowance cannot establish available slots.
2. Only if capacity and zero cost are confirmed, choose New project, krishi-mitra-ai-staging and [Mumbai ap-south-1](https://supabase.com/docs/guides/platform/regions) if offered. Confirm the plan remains Free. Stop on an upgrade prompt, conflicting project or unclear ownership. Keep the generated database password in a password manager.
3. Confirm the project reference, database version, region and Free status. Disable the [Data API](https://supabase.com/docs/guides/api/securing-your-api) for this dedicated app and verify access denial. Inspect grants, default privileges, Storage policies and Realtime publications. Never expose database credentials, operator JWTs or service-role keys to the browser. Do not change shared organization defaults.
4. Enforce SSL and download the project CA from the authenticated dashboard. Keep the CA and private environment settings outside source control. Test the [direct connection](https://supabase.com/docs/guides/database/connecting-to-postgres) from both the migration host and future Render host. Require hostname verification and the expected project reference. If IPv6 is unavailable, stop and validate an IPv4 session-pooler configuration separately before changing the current direct-only implementation. No transaction pooling or paid IPv4.
5. Follow the [migration](CLOUD_DATABASE_MIGRATION.md) and [storage](MODEL_STORAGE_INTEGRATION.md) procedures. Record only aggregate results and a redacted project reference. Operator secrets must never be injected into the runtime.

## Backend admission

Use the [DEP.1 managed settings](CLOUD_DEPLOYMENT_PLAN.md). Supply matching restricted runtime URLs for both services, the CA file, one exact API hostname, one HTTPS frontend origin and secure cookies. The existing authentication remains authoritative. The frontend and API need same-site HTTPS subdomains. Keep registration closed. Provision two synthetic identities through a restricted provisioning session. Confirm login, cross-owner denial, session expiry, logout, dashboard, farm, plot, crop, finance and database health. Empty staging must show no historical prices until data is authorized. Verify that registration, public schema access, publication, hosted AI and live weather remain closed. Do not run the local destructive test harness against Supabase.
