import asyncio
import logging
from time import monotonic
from email.parser import BytesParser
from email.policy import default
from fastapi import APIRouter,Request,HTTPException
from app.vision.preprocessing import MAX_BYTES
from app.vision.service import predict,info,ScreeningUnavailable,LOCK,load
from app.schemas.contracts import DiseaseResponse,ErrorResponse
router=APIRouter(prefix='/api/v1/disease',tags=['Disease screening'])
log = logging.getLogger(__name__)
INFERENCE_TIMEOUT=15
ERRORS={status:{'model':ErrorResponse} for status in [413,415,422,503]}
# Keep the published OpenAPI reason phrases stable across Python versions.
ERRORS[413]['description'] = 'Request Entity Too Large'
ERRORS[422]['description'] = 'Unprocessable Entity'
@router.get('/classes',responses=ERRORS)
def classes():return info()

@router.post('/predict',response_model=DiseaseResponse,responses=ERRORS,openapi_extra={'requestBody':{'required':True,'content':{'multipart/form-data':{'schema':{'type':'object','required':['image'],'properties':{'image':{'type':'string','format':'binary'},'crop_id':{'type':'string'}}}}}}})
async def disease(request:Request):
    content=request.headers.get('content-type','')
    if not content.lower().startswith('multipart/form-data') or '\r' in content or '\n' in content:raise HTTPException(415,'Use multipart/form-data with an image.')
    chunks=[];size=0
    async for chunk in request.stream():
        size+=len(chunk)
        if size>MAX_BYTES+65536:raise HTTPException(413,'Upload exceeds the 5 MiB image limit.')
        chunks.append(chunk)
    message=BytesParser(policy=default).parsebytes(('Content-Type: '+content+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+b''.join(chunks))
    if not message.is_multipart() or message.defects:raise HTTPException(422,'Malformed multipart upload.')
    image=None;mime=None;crop=None;seen=set()
    for part in message.iter_parts():
        name=part.get_param('name',header='content-disposition')
        if name not in ['image','crop_id'] or name in seen or part.is_multipart():raise HTTPException(422,'Use one image and optional crop_id only.')
        seen.add(name);payload=part.get_payload(decode=True)
        if payload is None:raise HTTPException(422,'Malformed upload part.')
        if name=='image':image=payload;mime=part.get_content_type()
        else:
            if len(payload)>100:raise HTTPException(422,'Crop identifier is too long.')
            try:crop=payload.decode('utf-8').strip() or None
            except UnicodeDecodeError:raise HTTPException(422,'Invalid crop identifier.') from None
    if image is None:raise HTTPException(422,'Image is required.')
    if len(image)>MAX_BYTES:raise HTTPException(413,'Image exceeds 5 MiB.')
    if mime not in ['image/jpeg','image/png','image/webp']:raise HTTPException(415,'Unsupported image MIME type.')
    started = monotonic()
    category, model_version = 'unexpected_failure', None
    cache_state = 'populated' if load.cache_info().currsize else 'empty'
    try:
        result = await asyncio.wait_for(asyncio.to_thread(predict,image,mime,crop),timeout=INFERENCE_TIMEOUT)
        category, model_version = 'completed', result.model_version
        return result
    except TimeoutError:
        category = 'response_timeout'
        raise HTTPException(503,'Inference timed out; retry later.') from None
    except ScreeningUnavailable as failure:
        category, model_version = failure.category, failure.model_version
        raise
    except HTTPException:
        category = 'input_rejected'
        raise
    finally:
        acquired = LOCK.acquire(blocking=False)
        if acquired:
            LOCK.release()
        log.info('screening id=%s category=%s duration_ms=%d model=%s cache_before=%s slot_after=%s',
                 request.state.request_id, category, int(1000*(monotonic()-started)), model_version,
                 cache_state, 'available' if acquired else 'held')
