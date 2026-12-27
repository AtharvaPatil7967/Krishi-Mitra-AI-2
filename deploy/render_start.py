"""Native Render entry point. No provisioning, migration or artifact downloads."""
import os
from hashlib import sha256
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]


def verify_models():
    manifest = ROOT / "deploy" / "managed-models.sha256"
    files = set()
    for line in manifest.read_text("ascii").splitlines():
        digest, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT / "models") or path in files:
            raise ValueError("Invalid model path")
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Model checksum mismatch")
        files.add(path)
    if len(files) != 132:
        raise ValueError("Incomplete model inventory")


def main():
    sys.path.insert(0, str(ROOT / "backend"))
    import uvicorn
    from sqlalchemy.engine import make_url
    from app.agents.provider import Config
    from app.main import app
    from app.forecasting.service import checked, registry
    from app.knowledge.embedding import assets
    from app.vision.service import prewarm

    settings = app.state.settings
    port = int(os.environ["PORT"])
    llm = Config()
    if not settings.managed_cloud or not 1 <= port <= 65535:
        raise RuntimeError("Managed environment required")
    if (llm.llm_provider != "disabled" or llm.llm_allow_network or llm.llm_daily_requests
            or settings.weather_provider != "disabled"):
        raise RuntimeError("External integrations must remain disabled")
    if not Path(make_url(settings.database_url).query["sslrootcert"]).is_file():
        raise RuntimeError("Missing database CA")
    verify_models()
    folder, manifest = registry()
    if len(manifest["checksums"]) != 125:
        raise RuntimeError("Unexpected forecast inventory")
    for name in manifest["checksums"]:
        checked(folder, name, manifest["checksums"])
    assets()
    prewarm()
    uvicorn.run(app, host="0.0.0.0", port=port, workers=1, access_log=False, proxy_headers=False)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        raise SystemExit("Managed startup refused (" + type(error).__name__ + ")") from None
