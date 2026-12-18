"""Synthetic bytes only for validation/mocked cases; explicit actual-model test uses acquired held-out image."""
import io,json
from pathlib import Path
from uuid import uuid4
import pytest,numpy as np
from PIL import Image
from fastapi.testclient import TestClient
from fastapi import HTTPException
from app.main import create_app
from app.vision.preprocessing import decode,hashes,ImageError,transform,MAX_BYTES
from app.vision.dataset import leaf_group,split_groups
from app.vision import service,api
client=TestClient(create_app())

def png(mode='RGB',size=(64,64)):
    buffer=io.BytesIO();Image.new(mode,size).save(buffer,format='PNG');return buffer.getvalue()

def test_decode_rgb_deterministic():
    image=decode(png('RGBA'),'image/png');assert image.mode=='RGB'
    assert np.array_equal(transform(image).numpy(),transform(image).numpy())
    assert tuple(transform(image).shape)==(3,224,224)
    assert hashes(image)==hashes(image.copy())

@pytest.mark.parametrize('data,mime',[(b'not image','image/png'),(png(),'image/jpeg'),(png(size=(5000,32)),'image/png')])
def test_invalid_images(data,mime):
    with pytest.raises(ImageError):decode(data,mime)

def test_groups_do_not_cross():
    records=[dict(label='Potato___healthy',official_split=s,leaf_id=str(i),source_path=str(i)) for s in ['train','test'] for i in (range(30) if s=='train' else range(30,40))]
    rows=split_groups(records);sets={s:{r['leaf_id'] for r in rows if r['split']==s} for s in ['train','validation','test']}
    assert not sets['train']&sets['validation'] and not sets['train']&sets['test']
    assert leaf_group('raw/color/Potato___healthy/a___test.JPG',{'test':['Potato___healthy:::1']})=='Potato___healthy:::1'

def test_acquired_manifest_no_contamination():
    path=Path(__file__).resolve().parents[2]/'data/processed/images/splits.json'
    if not path.exists():pytest.skip('Real acquired manifest absent')
    rows=json.loads(path.read_text())['records'];sets={s:{r['duplicate_component'] for r in rows if r['split']==s} for s in ['train','validation','test','external']}
    for a in sets:
        for b in sets:
            if a!=b:assert not sets[a]&sets[b]

def test_mocked_valid_upload(monkeypatch):
    from app.schemas.contracts import DiseaseResponse
    def fixture(*args):return DiseaseResponse(inference_id=uuid4(),status='abstained',crop_id=None,disease_id=None,confidence=.2,model_version='test-only',symptoms=[],guidance=[],citations=[],reason='test-only uncertain',sources=[])
    monkeypatch.setattr(api,'predict',fixture)
    response=client.post('/api/v1/disease/predict',files={'image':('fixture.png',png(),'image/png')})
    assert response.status_code==200 and response.json()['status']=='abstained'

@pytest.mark.parametrize('files,status',[({'image':('x.png',b'bad','image/png')},422),({'image':('x.svg',b'<svg/>','image/svg+xml')},415),({'image':('large.png',b'x'*(MAX_BYTES+1),'image/png')},413)])
def test_upload_errors(files,status):assert client.post('/api/v1/disease/predict',files=files).status_code==status

def test_model_absent(monkeypatch,tmp_path):
    monkeypatch.setattr(service,'ROOT',tmp_path)
    assert client.post('/api/v1/disease/predict',files={'image':('fixture.png',png(),'image/png')}).status_code==503

def test_integrity_and_busy(monkeypatch,tmp_path):
    (tmp_path/'active.json').write_text('{"run":"../escape","metadata_sha256":"bad"}');monkeypatch.setattr(service,'ROOT',tmp_path)
    with pytest.raises(HTTPException):service.artifact_files()
    service.LOCK.acquire()
    try:
        with pytest.raises(HTTPException) as error:service.predict(png(),'image/png')
        assert error.value.status_code==503
    finally:service.LOCK.release()

def test_actual_cpu_model():
    try:folder,meta=service.artifact_files()
    except HTTPException:pytest.skip('Locally trained checkpoint absent')
    root=folder.parents[2];example=meta['test_examples'][0];raw=(root/example['path']).read_bytes()
    image=Image.open(io.BytesIO(raw));mime=Image.MIME[image.format]
    response=client.post('/api/v1/disease/predict',files={'image':('heldout.jpg',raw,mime)})
    assert response.status_code==200,response.text
    assert response.json()['status'] in ['classified','abstained']
    assert response.json()['score_kind']=='uncalibrated_softmax'
    result=service.predict(raw,mime,'unsupported-test-crop');assert result.outcome=='unsupported' and result.disease_id is None
    blank=service.predict(png(),'image/png');assert blank.status=='abstained'


def test_timeout_response(monkeypatch):
    import time
    monkeypatch.setattr(api,'INFERENCE_TIMEOUT',.01)
    def slow(*args):time.sleep(.1)
    monkeypatch.setattr(api,'predict',slow)
    response=client.post('/api/v1/disease/predict',files={'image':('fixture.png',png(),'image/png')})
    assert response.status_code==503 and 'timed out' in response.json()['error']['message']

def test_decompression_bomb(monkeypatch):
    monkeypatch.setattr(Image,'MAX_IMAGE_PIXELS',1000)
    with pytest.raises(ImageError):decode(png(),'image/png')


def test_screening_diagnostics_distinguish_busy_and_load_failure(monkeypatch, caplog):
    import logging
    caplog.set_level(logging.INFO, logger='app.vision.api')
    files = {'image': ('private-filename.png', png(), 'image/png')}
    service.LOCK.acquire()
    try:
        busy = client.post('/api/v1/disease/predict', files=files)
    finally:
        service.LOCK.release()
    assert busy.status_code == 503
    assert 'category=worker_busy' in caplog.text and busy.headers['x-request-id'] in caplog.text

    def broken(*args):
        raise RuntimeError('private diagnostic details')
    monkeypatch.setattr(service, 'load', broken)
    folder, meta = service.artifact_files()
    example = folder.parents[2] / meta['test_examples'][0]['path']
    with Image.open(example) as image:
        mime = Image.MIME[image.format]
    failed = client.post('/api/v1/disease/predict', files={'image': ('private-filename.png', example.read_bytes(), mime)})
    assert failed.status_code == 503
    assert 'category=model_load_failed' in caplog.text and failed.headers['x-request-id'] in caplog.text
    assert 'private-filename' not in caplog.text
    assert 'private diagnostic details' not in caplog.text


@pytest.mark.parametrize('color, issue', [(0, 'too_dark'), (255, 'too_bright'), (128, 'too_little_detail')])
def test_unusable_pictures_skip_model(monkeypatch, color, issue):
    def must_not_load(*args):
        pytest.fail('Low-quality image should not reach the classifier')
    monkeypatch.setattr(service, 'load', must_not_load)
    buffer = io.BytesIO()
    Image.new('RGB', (64,64), (color,)*3).save(buffer, format='PNG')
    response = client.post('/api/v1/disease/predict', files={'image': ('synthetic.png', buffer.getvalue(), 'image/png')})
    assert response.status_code == 200
    result = response.json()
    assert (result['status'], result['screening_state'], result['quality_issue']) == ('abstained', 'insufficient_quality', issue)
    assert result['confidence'] is None and result['disease_id'] is None
