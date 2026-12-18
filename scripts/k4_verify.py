"""Check original integrity, artifacts, package output and regression evidence."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

ROOT=Path.cwd()
K5='--k5' in sys.argv
PRIVATE=ROOT/'.local/evaluations'/('phase-k5' if K5 else 'phase-k4')
G1=PRIVATE.parent/"phase-g-part1"
sys.path[:0]=[str(ROOT/"backend"),str(ROOT/"scripts")]
from app.core.loopback import install
install()
from app.agents.provider import Config
from app.core.config import Settings
from app.forecasting.service import registry
from app.knowledge.index import restore
from app.main import app
from app.vision.service import artifact_files
from verify_recovery import digest, inventory

def verify():
    settings=Settings()
    url=make_url(settings.database_url)
    assert (url.host,url.port,url.database)==("127.0.0.1",55432,"krishi_mitra")
    assert Config().llm_provider=="disabled"
    counts=json.loads((ROOT/".local/backups/42f73fb08e8747ef88ab169fa0a13613/manifest.json").read_bytes())["counts"]
    connection=create_engine(url,hide_parameters=True,connect_args={"connect_timeout":5})
    with connection.connect() as db:
        db.execute(text("SET TRANSACTION READ ONLY"))
        assert db.scalar(text("SELECT system_identifier::text FROM pg_control_system()"))=="7708424738918446024"
        current=inventory(db)
        assert current["migration"] =="0004"
        assert all(current[k]==v for k,v in counts.items() if k!="migration")
        archive=db.execute(text("SELECT count(*),md5(string_agg(record_hash, ',' ORDER BY id)) FROM price_observations")).one()
        assert tuple(archive)==(35479,"6ef06048a74737cec0942db073f1e28f")
        assert current["official_mandi.latest_reported"]==0 and current["farm_state.accounts"]==0
        assert not any(value for name,value in current.items() if name.startswith("farm_finance."))
        assert db.scalar(text("SELECT to_regnamespace('farm_environment') IS NULL"))
        rec=db.execute(text("SELECT artifact,model,checksum FROM knowledge_index WHERE slot=1")).one()
        ids=list(db.scalars(text("SELECT chunk_id FROM knowledge_vectors ORDER BY position")))
        index=restore(bytes(rec.artifact),ids,rec.model,rec.checksum)
        assert index.ntotal==20 and index.d==256
        assert sha256(bytes(rec.artifact)).hexdigest()=="b5549ba179f0a7a680a242c2b7c9d1b7d1ae8c01895ece674574a96279eadd85"
    connection.dispose()
    vision, meta=artifact_files()
    assert meta["research_only"] and digest(vision/"weights.pt")=="5664a34d2343322d0d28f95ce938c86f358a0b97094fc293d71bcaee720fc7b7"
    active, saved=registry()
    assert active.name=="20261117T194519Z-9cff0989"
    assert digest(active/"registry.json")=="42577281d56a2e9429811460495d205a14c9a237bf7c984a3c38e59875c00b1f"
    assert all(digest(active/name)==value for name,value in saved["checksums"].items())
    api=json.loads((ROOT/"docs/openapi.json").read_bytes())
    assert api==app.openapi() and len(api["paths"])==91
    study_dir=G1/(G1/"latest.txt").read_text().strip()
    study=json.loads((study_dir/"study.json").read_bytes())
    assert study["protocol_sha256"]==digest(ROOT/"docs/FORECAST_G_PART1_PROTOCOL.json")
    assert study["code_sha256"]==digest(ROOT/"scripts/run_market_research.py")
    assert study["features_sha256"]==digest(ROOT/"backend/app/forecasting/research_data.py")
    assert study["predictions_sha256"]==digest(study_dir/"final_predictions.csv")
    assert all(digest(study_dir/name)==record["sha256"] for name,record in study["packaged_artifacts"].items())
    assert not any(row["historical_gate"] for row in study["horizons"].values())

    text_log=(ROOT/".local"/("k5-full.log" if K5 else "k4-full.log")).read_text(encoding="utf-8-sig")
    repeat=PRIVATE/"regression-repeat.log"
    candidate=repeat.read_text(encoding="utf-8-sig") if repeat.exists() else ""
    package_log=candidate if "Verified native rehearsal:" in candidate else text_log
    run=re.search(r"Verified native rehearsal: ([a-f0-9]{32}) (\d+) files;",package_log)
    assert run and "Verified pinned historical weather" in package_log
    old_backend=ROOT/".local/staging/58e0efc6587f4719b4c9d56a1a9a221e/package/backend"
    if K5:
        old_backend=ROOT/'.local/staging/e7b941e08c494c8f8cbc40ff04b97d38/package/backend'
        assert 'Verified local TLS, Secure cookie, owner isolation and password revocation' in package_log
        assert 'server stopped' in package_log
    old_env=dict(__import__("os").environ,PYTHONPATH=str(old_backend))
    old=json.loads(subprocess.check_output([sys.executable,"-c",
        "import json; from app.main import app; print(json.dumps(app.openapi(),ensure_ascii=True))"],cwd=ROOT,env=old_env))
    assert len(old["paths"])==(91 if K5 else 90) and all(api["paths"][k]==v for k,v in old["paths"].items())
    for category, items in old["components"].items():
        assert all(api["components"][category][k]==v for k,v in items.items())
    dist=list((ROOT/"frontend/dist").rglob("*"))
    package=ROOT/".local/staging"/run[1]/"package"
    manifest=json.loads((package/"release.json").read_bytes())
    assert all(digest(package/name)==value for name,value in manifest["files"].items())
    assert all(digest(ROOT/f"backend/{source.relative_to(package/'backend').as_posix()}")==digest(source)
        for source in (package/"backend/app").rglob("*.py"))
    assert not any(p.suffix==".joblib" for p in package.rglob("*"))
    listed=subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z"],cwd=ROOT)
    files={ROOT/name.decode() for name in listed.split(b"\0") if name}
    files.update(p for p in dist if p.is_file())
    files.update(p for p in package.rglob("*") if p.is_file())
    public_secrets=[url.password,make_url(settings.farm_database_url).password]
    if Config().openai_api_key:
        public_secrets.append(Config().openai_api_key.get_secret_value())
    if settings.data_gov_api_key:
        public_secrets.append(settings.data_gov_api_key)
    secrets=[secret.encode() for secret in public_secrets if secret]
    assert len(secrets)>=2
    final=package
    old_release=json.loads((old_backend.parent/"release.json").read_bytes())
    assert all(digest(old_backend.parent/name)==value for name,value in old_release["files"].items())
    files.update(p for p in old_backend.parent.rglob("*") if p.is_file())
    files.update(p for p in PRIVATE.rglob("*") if p.is_file() and p.suffix in {".json",".py",".ps1",".html",".log"})
    assert len(saved["checksums"])==125
    assert "Verified populated private recovery" in text_log and "Verified synthetic lifecycle" in text_log
    assert settings.weather_provider=="disabled"
    files.update(PRIVATE.glob("*.json"))
    assert "Synthetic study account verified" in text_log
    files.update(PRIVATE.glob("*.log"))
    files.update((ROOT/".local").glob("k*.log"))
    operator_path=PRIVATE/"operator-run.txt"
    operator_id=None
    if operator_path.exists() and not __import__('os').environ.get('KM_K4_PREVIEW'):
        operator_id=operator_path.read_text().strip()
        dashboard=PRIVATE.parent/operator_id
        files.update(p for p in dashboard.iterdir() if p.is_file())
        assert digest(dashboard/"snapshot.json")== (dashboard/"snapshot.sha256").read_text().strip()
    scanned=0
    for file in files:
        if file.is_file():
            contents=file.read_bytes()
            assert all(secret not in contents for secret in secrets)
            scanned+=1
    bundle_size=lambda folder:sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())
    old_web=old_backend.parent/"web"
    new_web=package/"web"
    assert not any((new_web/path).exists() for path in ("dashboard.html","snapshot.json","snapshot.sha256"))
    sizes=dict(previous_bytes=bundle_size(old_web),compiled_bytes=bundle_size(new_web),
               environment_js_bytes=sum(p.stat().st_size for p in (new_web/"assets").glob("EnvironmentWorkspace-*.js")),
               environment_css_bytes=sum(p.stat().st_size for p in (new_web/"assets").glob("EnvironmentWorkspace-*.css")),
               planner_chunk_bytes=sum(p.stat().st_size for p in (new_web/"assets").glob("EnvironmentWorkspace-*")))
    benchmark_path=package.parent/"environment-benchmark.json"
    assert benchmark_path.is_file()
    study=json.loads(benchmark_path.read_bytes())
    assert study["record_non_mutation"] and study["direct_tool_numerical_agreement"]
    assert study["review_development"]["cases"]==study["review_development"]["exact_tool_status"]
    benchmark_path=package.parent/"manager-benchmark.json"
    assert benchmark_path.is_file()
    assert json.loads(benchmark_path.read_bytes())["stream_cancellation"]=="validated"
    report=dict(development=current["migration"],archive=archive[0],ordered_md5=archive[1],
        official_published=0,frontend_bundle=sizes,previous_paths=len(old["paths"]),paths=len(api["paths"]),package=run[1],
        package_files=int(run[2]),operator_id=operator_id,scanned_artifacts=scanned,
        api_peak=int(re.search(r"API peak working set \(bytes\) (\d+)",package_log)[1]),
        readiness=[float(x) for x in re.findall(r"Startup to readiness \(seconds\) ([\d.]+)",package_log)])
    report["final_ui_package"]=final.parent.name
    report["final_ui_bytes"]=bundle_size(final/"web")
    for file in ("recovery","readiness-load"):
        report[file]=json.loads((package.parent/(file+".json")).read_bytes())
    report["prior_vision_ms"]=json.loads((PRIVATE.parent/"phase-k2/vision.json").read_bytes())["inference_ms"]
    report["prior_lifecycle_steps"]=json.loads((PRIVATE.parent/"phase-k2/verification.json").read_bytes())["lifecycle_steps"]
    report["synthetic_lifecycle_replayed"]="Verified synthetic lifecycle and post-login evidence continuity" in text_log
    assert report["synthetic_lifecycle_replayed"]
    report["release_status"]="blocked"

    report["prior_mobile"]={}
    from statistics import median
    for label in ("before","after","final","quiet-before","quiet-final"):
        samples=json.loads((PRIVATE.parent/"phase-k1"/(label+".json")).read_bytes())["samples"]
        report["prior_mobile"][label]={"n":len(samples),**{key:median(row[key] for row in samples) for key in samples[0] if key!="element"}}
    assert report["prior_mobile"]["quiet-final"]["cls"]==0
    regression={}
    verdict={}
    checked_packages=[]
    suite_source={}
    repeat=PRIVATE/"regression-repeat.log"
    all_logs=[text_log]+([repeat.read_text(encoding="utf-8-sig")] if repeat.exists() else [])
    for log in all_logs:
        status=re.search(r"Regression exit codes (.+)",log)
        if not status:
            continue
        exit_codes=json.loads(status[1])
        proof=re.search(r"Verified native rehearsal: ([a-f0-9]{32}) (\d+) files;",log)
        assert proof
        checked_manifest=json.loads((ROOT/".local/staging"/proof[1]/"package/release.json").read_bytes())
        for field in ("backup","migration","locks","model_versions","index_version"):
            assert checked_manifest[field]==manifest[field]
        persistent=lambda evidence:{name:value for name,value in evidence["files"].items() if not name.startswith("web/")}
        assert persistent(checked_manifest)==persistent(manifest)
        if K5:
            assert checked_manifest==manifest
        if any(code==0 for key,code in exit_codes.items() if key in {"development_browser","compiled_browser"}):
            # A retained frontend result must cover the final build unless this suite is repeated below.
            if checked_manifest!=manifest:
                assert candidate and set(exit_codes).issubset({"backend","development_browser","compiled_browser","operator"})
        checked_packages.append(proof[1])
        backend=re.search(r"=+ (\d+) passed in [\d.]+s .*?=+",log)
        browser=[int(value) for value in re.findall(r"^\s*(\d+) passed \(",log,re.M)]
        for suite in ("backend","development_browser","compiled_browser","operator"):
            if suite not in exit_codes:
                continue
            verdict[suite]=exit_codes[suite]
            suite_source[suite]=proof[1]
            if suite=="backend":
                if exit_codes[suite]==0:
                    assert backend
                    regression[suite]=int(backend[1])
            else:
                # Failed browser suites still have a partial 'N passed' summary, except when no tests start.
                if exit_codes[suite]==0:
                    regression["private_base" if suite=="operator" else suite]=browser.pop(0)
                elif len(browser)>sum(exit_codes.get(name)==0 for name in ("development_browser","compiled_browser","operator")
                                      if ("development_browser","compiled_browser","operator").index(name)>
                                         ("development_browser","compiled_browser","operator").index(suite)):
                    browser.pop(0)
    if verdict:
        report["regression_exit_codes"]=verdict
        report["regression_packages"]=checked_packages
    if verdict=={"backend":0,"development_browser":0,"compiled_browser":0,"operator":0}:
        assert K5 or all(suite_source[key]==run[1] for key in ("development_browser","compiled_browser"))
        report.update(regression)
    assert all(x in package_log for x in ("Verified encrypted recovery startup and farmer workflow","Verified 0008 protected rollback refusal","Verified isolated account security 0008"))
    assert manifest['migration']=='0008'
    report["isolated_migration"]="0008"
    report["security"]=json.loads((package.parent/'security.json').read_bytes())
    report["postgres_peak"]=int(re.search(r"PostgreSQL postmaster peak\(bytes\) and configured shared_buffers/work_mem: (\d+)",package_log)[1])
    prior={"f11fdb58-098f-4c38-be24-7a04a0f737ee","aea6228d-c746-440b-83e5-c4db649f340c","bf22f220-8736-4e5a-b49c-29c0ba0a13ea",
        "66719ef9-da61-4a87-897b-db4dcc02a0ce",
        "8365e02d-c4af-43e5-8124-caa8989fc582",
        "16b9aaf6-c010-4ddd-820b-1c206c2d9149","40cade49-7e1f-434c-b833-723988b3acb8",
        "97c3400e-0677-4cd4-91d8-af0e6b45a223","66799ab3-a213-4522-8382-7168176a221f",
        "1169f195-f00b-442f-b5c2-a20a7a0ea326","03da60ae-593d-4172-9880-617fc3241356",
        "da501ce0-1bef-47cc-b14a-b5ddefcb3fc4","d702a4dc-5647-44b7-aa31-6ff7f0452ca0",
        "c3b13456-82fc-41c9-b2f0-624976c868fa","165b067c-b07e-45dd-a7f7-8c796f920879",
        "3b7ac4ad-f75c-4865-8f01-2ea412d14bab","31bee89b-2dc7-4447-9a60-84f32ab7a14f",
    }
    if K5:
        prior.add('889065c7-dc9a-4ea4-979a-5112f2bb773d')
    operator_counts={}
    for path in PRIVATE.glob("operator-????????-????-????-????-????????????.log"):
        if path.stem[9:] not in prior and path.stem[9:]!=operator_id:
            continue
        summary=re.search(r"^\s*(\d+) passed",path.read_text(encoding="utf-8-sig"),re.M)
        if summary:
            operator_counts[path.stem[9:]]=int(summary[1])
    report["private_derived"]=operator_counts
    if "private_base" in report:
        report["private_operator"]=report["private_base"]+sum(operator_counts.values())
        report["total"]=report["backend"]+report["development_browser"]+report["compiled_browser"]+report["private_operator"]
    locale_files={name:(ROOT/"frontend/src/locales"/(name+".ts")).read_text("utf-8") for name in ("en-IN","hi-IN","mr-IN")}
    locale_messages={name:json.JSONDecoder().raw_decode(text.removeprefix("export default "))[0] for name,text in locale_files.items()}
    canonical=set(locale_messages["en-IN"])
    report["locale_keys"]=len(canonical)
    report["missing_locale_keys"]=sum(len(canonical-set(value)) for name,value in locale_messages.items() if name!="en-IN")
    assert report["missing_locale_keys"]==0 and all(canonical==set(keys) for keys in locale_messages.values())
    assert set(operator_counts)==prior|({operator_id} if operator_id else set()) and report["total"]>=665
    assert sum(operator_counts[k] for k in prior)==(208 if K5 else 188) and report['private_base']==3
    assert not operator_id or operator_counts[operator_id]>=(21 if K5 else 20)
    assert report['backend']>=384 and report['development_browser']>=54 and report['compiled_browser']>=54
    assert report['locale_keys']>=306
    report["practice_tests"]=int(re.search(r"(\d+) passed",(PRIVATE/"study-tests.log").read_text("utf-8-sig"))[1])
    assert "keyboard retry retains weather inputs" in text_log
    assert report["practice_tests"]>=30
    report["operations_tests"]=int(re.search(r"(\d+) passed",(PRIVATE/"ops.log").read_text("utf-8-sig"))[1])
    assert report["operations_tests"]==7
    report["combined_total"]=report["total"]+report["practice_tests"]+report["operations_tests"]
    report["baseline_comparable"]=report["total"]+report["practice_tests"]
    controls=json.loads((PRIVATE/'controls.json').read_bytes())
    assert controls['package']==run[1] and controls['authenticated_files']==report['recovery']['files']
    assert report['recovery']['negative_checks']==3 and report['recovery']['tables']==18
    assert len(controls['failures_rejected'])==12
    assert all(digest(ROOT/path)==value for path,value in json.loads((PRIVATE/'inventory.json').read_bytes())['hashes'].items())
    report['control_timings']=controls['timings']
    report['negative_startup_checks']=len(controls['failures_rejected'])
    report['security_events']={key:len(re.findall(r"security.audit: event="+key+r" ",package_log))
        for key in ('login','logout','registration','access_denied','rate_limit','export','request_deletion')}
    for sensitive in ('synthetic fixture passphrase','another synthetic credential','incorrect private password','synthetic account control phrase','synthetic private metadata'):
        assert sensitive not in text_log and sensitive not in candidate
    assert 'event=export' in package_log and 'event=request_deletion' in package_log
    readiness=json.loads((PRIVATE.parent/"phase-k3/readiness.json").read_bytes())
    assert all(digest(ROOT/"docs"/(name+".md"))==expected for name,expected in readiness["materials"].items())
    assert digest(ROOT/"scripts/k3_study.py")==readiness["recorder"]
    assert readiness["comparison"][1]["id"]=="58e0efc6587f4719b4c9d56a1a9a221e"
    assert not readiness["genuine_collection"]
    report["study_collection_enabled"]=readiness["genuine_collection"]
    report["practice_records"]=readiness["practice"]["sessions"]
    report["audit_events_checked"]=0
    for line in package_log.splitlines():
        if " INFO security.audit: " in line:
            assert re.fullmatch(r"event=(login|logout|registration|access_denied|rate_limit|account_security|export|request_deletion|sign_out_all|password) id=[0-9a-f-]{36} (status=[1-5][0-9]{2}|result=success)",line.split(' INFO security.audit: ',1)[1])
            report["audit_events_checked"]+=1
    assert report["audit_events_checked"]>0
    report["printable_sha256"]=digest(PRIVATE.parent/"phase-k3/sheets.html")
    if operator_id:
        k4=json.loads((PRIVATE/'readiness.json').read_bytes())
        snapshot=json.loads((dashboard/'snapshot.json').read_bytes())
        assert snapshot['sections'][-1]['evidence'][PRIVATE.name]['sha256']==sha256(json.dumps(k4,sort_keys=True,default=str).encode()).hexdigest()
        assert k4['recovery']==report['recovery'] and k4['controls']==controls
    if K5:
        assert report["combined_total"]>=740
        for name in ('tls','resources','planner-http-benchmark','manager-benchmark'):
            details=json.loads((package.parent/(name+'.json')).read_bytes())
            report[name]=details if name!='manager-benchmark' else details['workloads']
        assert 'Verified compatible prior K4 package startup and K5 return at unchanged 0008' in package_log
        assert report['resources']['api_cpu_seconds']>0
        assert report['tls']['gzip_bytes']<report['tls']['asset_bytes']
        assert report['tls']['owners']==2 and report['resources']['samples']>0
        assert not any(p.suffix in {'.key','.pem','.tmp','.dump'} for p in package.parent.glob('**/*') if 'pgdata' not in p.parts)
        extra=int(re.search(r"(\d+) passed",(PRIVATE/'infra.log').read_text('utf-8-sig'))[1])
        assert 'synthetic browser passphrase' not in candidate
        assert extra>=29
        report['infra_tests']=extra
        report['performance']={}
        for kind in ('plain','gzip'):
            data=json.loads((PRIVATE/(kind+'.json')).read_text('utf-8-sig'))
            assert data['compression']==(kind=='gzip') and len(data['samples'])==5
            report['performance'][kind]={k:dict(median=median(x[k] for x in data['samples']),maximum=max(x[k] for x in data['samples']))
                for k in ('overviewMs','marketReadyMs','chartMs','lcpMs','cls','initialRequests','priceRequests','initialAssetBytes','marketAssetBytes')}
        assert json.loads((PRIVATE/'candidate.json').read_bytes())['manifest_sha256']==digest(package/'release.json')
        report['combined_total']+=extra
    target=PRIVATE/"verification.json"
    if K5 and '--k5b' in sys.argv:
        target=PRIVATE.parent/'phase-k5b/baseline-integrity.json'
    if K5 and '--k5c' in sys.argv:
        target=PRIVATE.parent/'phase-k5c/baseline-integrity.json'
    if K5 and '--k6' in sys.argv:
        target=PRIVATE.parent/'phase-k6/baseline-integrity.json'
    if K5 and '--l0' in sys.argv:
        target=PRIVATE.parent/'phase-l0/baseline-integrity.json'
    target.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report))


if __name__=="__main__":
    try:
        if not __debug__:
            raise RuntimeError("Assertions required")
        verify()
    except Exception as error:
        from traceback import extract_tb
        print("Verification stopped",type(error).__name__,"line",extract_tb(error.__traceback__)[-1].lineno)
        raise SystemExit(1) from None
