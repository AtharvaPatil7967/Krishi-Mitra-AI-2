"""Synthetic fixtures test the offline gates, never model performance."""
import hashlib
import io
from pathlib import Path
import sys

from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import vision_phase_b as phase


def sample(root):
    image = Image.effect_noise((80, 80), 60).convert('RGB')
    stream = io.BytesIO()
    image.save(stream, 'PNG')
    raw = stream.getvalue()
    (root/'a.png').write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    source = dict(source_id='fixture', publisher='Test', revision='fixture-v1', spdx='CC0-1.0',
                  rights_evidence='Synthetic fixture', historical_overlap_review='Fixture only', reviewer='Test', url='https://example.org/example',
                  approval='approved', permitted_partitions=['train','external'])
    row = dict(image_id='one', partition='train', source_id='fixture', label=phase.CLASSES[0],
               label_evidence='Synthetic fixture', label_reviewer='Test', independence_group='site-1', study_id='study-1',
               groups={'session':'capture-1'}, path='a.png', sha256=digest)
    return {'version':1,'sources':[source], 'images':[row]}


@pytest.mark.parametrize('field,value,match',[
    ('approval','pending','unapproved'),
    ('spdx','unknown','License'),
    ('permitted_partitions',['external'],'unauthorized partition')])
def test_rights_are_required(tmp_path, field, value, match):
    bundle=sample(tmp_path)
    bundle['sources'][0][field]=value
    with pytest.raises(ValueError,match=match):
        phase.audit(bundle,tmp_path,{})


@pytest.mark.parametrize('changes,match',[
    ({'label':'invented_disease'},'Unapproved label'),
    ({'sha256':'0'*64},'checksum'),
    ({'path':'../a.png'},'Invalid image path')])
def test_invalid_image_metadata(tmp_path,changes,match):
    bundle=sample(tmp_path)
    bundle['images'][0].update(changes)
    with pytest.raises(ValueError,match=match):
        phase.audit(bundle,tmp_path,{})


def test_groups_and_historical_overlap(tmp_path):
    bundle=sample(tmp_path)
    old=bundle['images'][0]
    assert phase.audit(bundle,tmp_path,{})=={('train',phase.CLASSES[0]):1}
    (tmp_path/'historic').mkdir()
    (tmp_path/'historic'/'a.png').write_bytes((tmp_path/'a.png').read_bytes())
    historical = dict(old, path=r'historic\a.png')
    assert len(phase.historical_bank(tmp_path,[historical],[]))==1
    fp=phase.fingerprint(tmp_path,old['path'],old['sha256'])
    with pytest.raises(ValueError,match='Historical overlap'):
        phase.audit(bundle,tmp_path,{fp[0]:fp})
    new=dict(old,image_id='two',partition='external')
    bundle['images'].append(new)
    with pytest.raises(ValueError,match='source study'):
        phase.audit(bundle,tmp_path,{})
    new['study_id']='other'
    with pytest.raises(ValueError,match='Capture group'):
        phase.audit(bundle,tmp_path,{})
    new['groups']={'session':'other'}
    with pytest.raises(ValueError,match='Duplicate candidate'):
        phase.audit(bundle,tmp_path,{})


def test_resized_duplicate(tmp_path):
    bundle=sample(tmp_path)
    old=bundle['images'][0]
    with Image.open(tmp_path/'a.png') as image:
        image.resize((160,160),Image.Resampling.NEAREST).save(tmp_path/'b.png')
    digest=hashlib.sha256((tmp_path/'b.png').read_bytes()).hexdigest()
    bundle['images'].append(dict(old,image_id='two',path='b.png',sha256=digest))
    with pytest.raises(ValueError,match='Duplicate candidate'):
        phase.audit(bundle,tmp_path,{})


def test_paired_comparison_and_uncertainty():
    labels=[*phase.CLASSES,'unknown_crop','non_leaf']
    rows=[{'image_id':label,'label':label,'partition':'external','independence_group':'fixture-group'} for label in labels]
    source='a'*64
    baseline={'version':phase.BASELINE_VERSION,'checkpoint_sha256':phase.BASELINE_SHA}
    candidate={'version':'fixture','checkpoint_sha256':'b'*64}
    def report(model, accepting_unknown):
        return dict(model=model,manifest_sha256=source,predictions=[
            dict(image_id=label,probabilities=[float(i==(n%7)) for i in range(7)],
                accepted_label=phase.CLASSES[n%7] if n<7 or accepting_unknown else None)
            for n,label in enumerate(labels)])
    old,new=report(baseline,True),report(candidate,False)
    registration=dict(protocol='phase-b-v1',manifest_sha256=source,baseline=baseline,candidate=candidate)
    result=phase.compare({'images':rows},source,old,new,registration)
    assert result['candidate']['macro_f1']==1
    assert result['paired_macro_f1_uncertainty']['ci95'] is None
    assert result['candidate']['brier']==result['candidate']['ece10']==0
    assert result['candidate']['unknown_acceptance']['non_leaf']['hits']==0
    assert result['candidate']['unknown_acceptance']['non_leaf']['wilson95'][1] > .5
    assert result['baseline']['unknown_acceptance']['non_leaf']['hits']==1
    new['predictions'][0]['probabilities']=[float('nan')]*7
    with pytest.raises(ValueError,match='probabilities'):
        phase.compare({'images':rows},source,old,new,registration)
    new=report(candidate,False)
    new['predictions'].pop()
    with pytest.raises(ValueError,match='same images'):
        phase.compare({'images':rows},source,old,new,registration)


def test_calibration_partition_requires_review_and_a_separate_study(tmp_path):
    bundle = sample(tmp_path)
    item = bundle['images'][0]
    bundle['sources'][0]['permitted_partitions'].append('calibration')
    item['partition'] = 'calibration'
    with pytest.raises(ValueError, match='version 2'):
        phase.audit(bundle, tmp_path, {})
    bundle['version'] = 2
    assert phase.audit(bundle, tmp_path, {}) == {('calibration', phase.CLASSES[0]): 1}
    original = dict(item, image_id='train', partition='train')
    bundle['images'].append(original)
    with pytest.raises(ValueError, match='study'):
        phase.audit(bundle, tmp_path, {})
