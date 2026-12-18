import hashlib
from io import BytesIO
import json
import threading
from pathlib import Path
from functools import lru_cache
from uuid import uuid4
from fastapi import HTTPException
from app.vision.dataset import CLASSES
from app.vision.preprocessing import decode, ImageError, quality_issue, transform
from app.services.preprocessing import canonical
ROOT=Path(__file__).resolve().parents[3]/'models/vision'
LOCK=threading.BoundedSemaphore(1)

class ScreeningUnavailable(HTTPException):
    def __init__(self, category, detail, model_version=None):
        super().__init__(503, detail)
        self.category = category
        self.model_version = model_version


def artifact_files():
    try:
        pointer=json.loads((ROOT/'active.json').read_text());folder=(ROOT/pointer['run']).resolve()
        if folder.parent!=ROOT.resolve():raise ValueError()
        data=folder/'metadata.json'
        raw = data.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=pointer['metadata_sha256']:raise ValueError()
        meta=json.loads(raw)
        if meta['classes']!=CLASSES:raise ValueError()
        weights=folder/'weights.pt'
        with weights.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest()!=meta['weights_sha256']:raise ValueError()
        return folder,meta
    except (OSError,KeyError,ValueError):raise ScreeningUnavailable('artifact_unavailable','Disease model unavailable or integrity check failed.') from None

@lru_cache(maxsize=1)
def load(run,weight_hash):
    import torch
    from app.vision.model import backbone
    torch.set_num_threads(2)
    raw = (ROOT / run / 'weights.pt').read_bytes()
    if hashlib.sha256(raw).hexdigest() != weight_hash:
        raise ValueError('Checkpoint bytes changed before loading')
    data = torch.load(BytesIO(raw), map_location='cpu', weights_only=True)
    model = backbone(False)
    model.load_state_dict(data['backbone'])
    head = torch.nn.Linear(data['mean'].numel(), len(CLASSES))
    head.load_state_dict(data['head'])
    head.eval()
    return model, head, data['mean'], data['scale']


def checked_model(folder, meta):
    try:
        return load(folder.name, meta['weights_sha256'])
    except (OSError, ValueError, RuntimeError, KeyError, ImportError):
        raise ScreeningUnavailable('model_load_failed', 'Disease model cannot be loaded.', folder.name) from None


def prewarm():
    folder, meta = artifact_files()
    model, head, mean, scale = checked_model(folder, meta)
    import torch
    from PIL import Image
    from app.vision.model import color_features

    # Exercise the real CPU kernel and preprocessing without using a farmer upload.
    image = Image.new('RGB', (224, 224))
    with torch.inference_mode():
        feature = (model(transform(image).unsqueeze(0))[0]
                   if meta['selected'] == 'mobilenet_v3_small' else torch.tensor(color_features(image)))
        head((feature - mean) / scale)


def info():
    folder,meta=artifact_files()
    return {'model_version':folder.name,'research_only':True,'external_accuracy':meta['external']['raw']['accuracy'],'crops':[{'id':canonical(crop),'name':crop} for crop in ['Potato','Tomato']],'classes':[{'label':label,'crop_id':canonical(label.split('___')[0]),'disease_id':label.split('___')[1]} for label in CLASSES],'limitations':['Research screening only; field reliability is limited.','Unknown crops or diseases can still receive high scores.','No treatment recommendations or calibrated probabilities.']}

def predict(data, mime, crop_id=None):
    if not LOCK.acquire(blocking=False):
        raise ScreeningUnavailable('worker_busy', 'Vision service busy; retry shortly.')
    try:
        try:
            image = decode(data, mime)
        except ImageError as error:
            raise HTTPException(422, str(error)) from None
        folder, meta = artifact_files()
        issue = quality_issue(image)
        state, outcome, label, score, reason = 'uncertain', 'uncertain', None, None, None
        if crop_id and crop_id not in {canonical('Potato'), canonical('Tomato')}:
            state, outcome = 'unsupported_input', 'unsupported'
            reason = 'The selected crop is unsupported. Choose potato or tomato for this screening.'
        elif issue:
            state = 'insufficient_quality'
            reason = issue[1]
        else:
            import numpy as np
            if float(np.asarray(image, dtype=float).std() / 255) < meta.get('quality_std_min', 0):
                state = 'insufficient_quality'
                issue = ('low_variability', 'The photo has too little visible variation. Retake it with the leaf in focus.')
                reason = issue[1]
            else:
                model, head, mean, scale = checked_model(folder, meta)
                import torch
                from app.vision.model import color_features
                with torch.inference_mode():
                    feature = (model(transform(image).unsqueeze(0))[0] if meta['selected'] == 'mobilenet_v3_small'
                               else torch.tensor(color_features(image)))
                    probabilities = torch.softmax(head((feature - mean) / scale), 0)
                    score, label = float(probabilities.max()), CLASSES[int(probabilities.argmax())]
                predicted_crop, disease = label.split('___')
                if score < meta['abstention']['threshold']:
                    reason = 'The model could not identify a supported leaf condition. Try a clearer photo of one leaf.'
                elif crop_id and canonical(predicted_crop) != crop_id:
                    reason = 'The model result conflicts with the selected crop. Check the crop and photo.'
                else:
                    state, outcome = ('healthy' if disease == 'healthy' else 'disease_detected'), 'predicted'

        from app.schemas.contracts import DiseaseResponse
        accepted = outcome == 'predicted'
        return DiseaseResponse(
            inference_id=uuid4(), status='classified' if accepted else 'abstained',
            crop_id=canonical(label.split('___')[0]) if accepted else crop_id,
            disease_id=label.split('___')[1] if accepted else None,
            confidence=score, model_version=folder.name, symptoms=[], guidance=[], citations=[],
            reason=reason, sources=[], outcome=outcome, supported_classes=CLASSES,
            screening_state=state, quality_issue=issue[0] if state == 'insufficient_quality' else None,
            score_kind='uncalibrated_softmax',
            warnings=['Research/demo screening, not a definitive agricultural diagnosis.',
                      'Internal lab-background accuracy does not establish Indian field performance.',
                      'Unknown diseases/crops may still produce confident errors.',
                      'No reviewed treatment guidance is available. Ask a qualified agricultural expert.'],
        )
    finally:
        LOCK.release()
