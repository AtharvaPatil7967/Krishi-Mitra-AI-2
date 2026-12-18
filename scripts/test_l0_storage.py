"""Local storage tests use fake capacity, local fixtures and process-scoped config."""
from pathlib import Path
import json, os, subprocess, sys, tempfile
from types import SimpleNamespace
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'deploy'))
import l0_storage as storage


def test_budget_at_warning_boundary():
    assert storage.assess(17,2,15,10)=='ok'
    assert storage.assess(17,2.01,15,10)=='warning'


def test_reserve_blocks_even_before_drive_is_full():
    assert storage.assess(17,7,15,10)=='warning'
    assert storage.assess(17,7.01,15,10)=='block'


def test_invalid_estimates_fail_closed():
    for n in (-1,float('inf'),float('nan')):
        with pytest.raises(ValueError):
            storage.assess(50,n,25,15)
    with pytest.raises(ValueError):
        storage.assess(100,5,10,15)


def test_drives_have_distinct_reserves():
    status=storage.capacity(2,2,usage=lambda _:SimpleNamespace(free=16*2**30,used=1))
    assert status['C']['state']=='warning'
    assert status['D']['state']=='block'


def test_build_gate_raises(monkeypatch):
    monkeypatch.setattr(storage,'capacity',lambda *a:{'C':{'state':'block'}})
    with pytest.raises(RuntimeError):
        storage.require(1,1)


def test_cli_fails_for_overbudget():
    r=subprocess.run([sys.executable,storage.__file__,'--preflight','--d-required','999999'],
                     capture_output=True)
    assert r.returncode==2 and json.loads(r.stdout)['drives']['D']['state']=='block'


def test_size_report_does_not_modify_files(tmp_path):
    (tmp_path/'a').write_bytes(b'abc')
    (tmp_path/'b.kmbackup').write_bytes(b'12345')
    assert storage.directory_size(tmp_path)=={'bytes':8,'skipped':0}
    assert storage.directory_size(tmp_path,'.kmbackup')['bytes']==5
    assert (tmp_path/'a').read_bytes()==b'abc'
    assert storage.directory_size(tmp_path/'absent')['bytes'] is None


def test_report_omits_redirects(tmp_path,monkeypatch):
    hidden=tmp_path/'link'
    hidden.mkdir()
    (hidden/'secret').write_bytes(b'never counted')
    monkeypatch.setattr(storage,'redirected',lambda p:p==hidden)
    assert storage.directory_size(tmp_path)=={'bytes':0,'skipped':1}


def test_no_engine_is_reported_without_fabricated_usage(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'WORK',tmp_path)
    assert storage.docker_metrics(tmp_path)==dict(status='unavailable',disks=[],metrics=[])


def test_project_cache_scope():
    original=os.environ.get('TEMP')
    env=json.loads(subprocess.check_output(['pwsh.exe','-NoProfile','-Command',
         ". ./deploy/use-d-work.ps1; @($env:TEMP,$env:TMP,$env:TMPDIR,$env:PIP_CACHE_DIR,"
         "$env:npm_config_cache,$env:HF_HOME,$env:HF_HUB_CACHE,$env:HF_DATASETS_CACHE,$env:TORCH_HOME,"
         "$env:JOBLIB_TEMP_FOLDER,$env:MPLCONFIGDIR,$env:NUMBA_CACHE_DIR) | ConvertTo-Json"],cwd=ROOT))
    assert len(env)==12 and all(Path(p).is_dir() and Path(p).resolve().is_relative_to(storage.WORK) for p in env)
    assert os.environ.get('TEMP')==original

