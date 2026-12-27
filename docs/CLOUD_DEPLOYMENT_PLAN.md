# Managed deployment plan · DEP.1

This replaces the mandatory local container workflow for future hosting. The existing [infrastructure proposal](CLOUD_INFRASTRUCTURE_PLAN.md), [recovery plan](DEPLOYMENT_BACKUP_RECOVERY.md) and Docker rehearsal files remain historical references. No live endpoint or account has been provisioned.

## Vercel

Use frontend as the project root, Node 22.x (at least 22.12), npm ci, npm run build and dist. Vite loads index.html → src/main.tsx → App.tsx. Hash navigation preserves the current panel on refresh without server rewrites. Leave the UI, animations and reduced motion settings intact. Set VITE_API_BASE_URL to the HTTPS API origin before building. Never put credentials in browser variables. Production without an explicit origin uses same-origin requests for packaged builds. Vercel builds require an explicit HTTPS origin. Confirm the compiled connect-src and test a direct refresh on /#farm.

Use two HTTPS subdomains of one controlled registrable domain, for example app.example.org and api.example.org. The Vercel and Render default domains are cross-site. Strict cookies will prevent reliable login across them. Keep the host-only, HttpOnly, Secure, SameSite=Strict cookie scoped to /api/v1/farm. Require the exact Origin and X-KM-Farm header for writes. Do not broadly allow preview domains. Provision synthetic accounts separately. Managed registration is closed.

## Render native Python

Use repository root, Linux x86-64, CPython 3.13.18, glibc 2.28 or later and CPU wheels. Test the native image, OpenMP runtime and wheel availability before promotion. Build with

    python -m pip install --only-binary=:all: --require-hashes --extra-index-url https://download.pytorch.org/whl/cpu -r deploy/render-cpu.lock && python -m pip check

After separately authorized artifact staging, start with

    python deploy/render_start.py

This starts backend/app/main.py app on 0.0.0.0 and the platform PORT with one Uvicorn worker. No reload, migrations, startup downloads or access logs. Set these service variables outside Git.

    PYTHON_VERSION=3.13.18
    WEB_CONCURRENCY=1
    OMP_NUM_THREADS=2
    KM_MANAGED_CLOUD=true
    KM_TRUSTED_HOSTS=["api.example.org"]
    KM_CORS_ORIGINS=["https://app.example.org"]
    KM_FARM_SECURE_COOKIE=true
    KM_DOCS_ENABLED=false
    KM_VISION_PREWARM=true
    KM_WEATHER_PROVIDER=disabled
    LLM_PROVIDER=disabled
    LLM_ALLOW_NETWORK=false
    LLM_DAILY_REQUESTS=0

Supply KM_DATABASE_URL and KM_FARM_DATABASE_URL as matching service secrets. Do not import the laptop .env. Leave government and LLM keys unset. Health probe GET /health confirms process startup. Verify the provider probe Host is allowed and require GET /api/v1/health/database plus synthetic login, logout and session revocation before admitting traffic. Keep the origin access-restricted. CORS alone cannot enforce private access. Verify TLS termination, rate limits, log redaction and the existing K.6 release gates. No render.yaml auto-provisioning or cron definitions while permissions and sizing are pending. The existing mandi-collection-task.ps1 remains a local operator script.

## Supabase PostgreSQL and Storage

Use the direct db.<project-ref>.supabase.co host, explicit 5432, database postgres, postgresql+psycopg driver, km_runtime login and a URL-encoded password. The only URL query parameters are sslmode=verify-full and sslrootcert=/etc/secrets/db.crt. Mount the provider CA as a secret file. Confirm the Render network can reach the direct endpoint over IPv6 or already available IPv4. The current validator intentionally rejects poolers. Session pooling would need separate validation of names, startup options, timeouts, prepared statements and transaction-local identity. The two SQLAlchemy pools allow up to 12 connections per worker.

1. Rehearse in an empty isolated project after approval. Review backend/migrations/versions/0001 through 0008 for owner grants, role creation rights, SECURITY DEFINER search paths, custom schemas, session settings and RLS. The local restored instance used plpgsql only. FAISS runs in Python. No pgvector requirement. Keep private schemas out of the Data API and review default public schema grants.
2. Provision a separate migration identity and the required mandi roles. Ensure km_runtime cannot own schemas, bypass RLS, create roles or administer the instance. Check deploy/farm_database.py grants. Use backend/alembic.ini with an explicit isolated migration connection. Never point migrations at the original 0004 database or execute them as a web startup action.
3. Authenticate backups and rehearse a clean restore first. Transfer only reviewed, permitted data using a separate plan. Do not upload the local dump. Compare UTC fingerprints, ordered historical hashes, FAISS mapping and counts before allowing writes. Test cross-account denial and recovery. Keep previous service and database intact until sign-off. On failure isolate the candidate, switch traffic back and restore to a new target.
4. Require private Storage buckets and access policies, retention and approved costs before any upload. See [artifact plan](MODEL_ARTIFACT_DEPLOYMENT.md). Validate recovery independently of this Windows account.

Provider references include [Vercel Vite](https://vercel.com/docs/frameworks/frontend/vite), [Render service ports](https://render.com/docs/web-services), [Supabase connection modes](https://supabase.com/docs/guides/database/connecting-to-postgres) and [SSL enforcement](https://supabase.com/docs/guides/database/connecting-to-postgres/ssl-enforcement).
