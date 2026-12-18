"""Release boundary tests, independent of Docker and private account contents."""
import io
from pathlib import Path
import sys
from types import SimpleNamespace
from zipfile import ZipFile
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'deploy'))
from k6_package import encode, preflight, scan


def test_zip_is_canonical():
    entries={'deploy/setup.py':b'pass','frontend/src/app.ts':b'export {}'}
    output=encode(entries)
    assert output==encode(dict(reversed(list(entries.items()))))
    with ZipFile(io.BytesIO(output)) as z:
        assert z.testzip() is None and z.namelist()==sorted(entries)


def test_package_rejects_private_material():
    for name in ('.env','frontend/.env','data/foo.json','docs/key.pem','deploy/login.key',
                 'backend/user.jpg','docs/dashboard.html','docs/snapshot.json','.local/report.md',
                 'backend/../docs/report.md','frontend/dist/index.html','D:/data.txt'):
        with pytest.raises(ValueError):
            encode({name:b''})


def test_migration_and_template_included():
    assert encode({'.env.example':b'','deploy/compose.empty.env':b'','backend/alembic/versions/0008.py':b''})


def test_low_space_blocks_each_drive():
    for drive in ('C:/','D:/'):
        with pytest.raises(RuntimeError):
            preflight(lambda name: SimpleNamespace(free=(9 if drive==name else 20)*2**30))
    preflight(lambda name: SimpleNamespace(free=10*2**30))


def test_scan_fails_closed_without_reflection(tmp_path):
    fixture=tmp_path/'test.txt'
    needle='synthetic_canary'
    fixture.write_text(needle)
    with pytest.raises(RuntimeError) as error:
        scan([fixture],[needle])
    assert needle not in str(error.value)

