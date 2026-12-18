"""Reauthenticated, owner-scoped operations. No recovery delivery or automatic deletion."""
from datetime import datetime
import json
import logging
from typing import Literal

from fastapi import APIRouter,Depends,HTTPException,Request,Response
from pydantic import Field,SecretStr,model_validator

from app.farm.auth import (clear_session,connection,matches,mutation,password_hash,
                           rate_limit,security_available,sql)
from app.farm.service import profile
from app.schemas.contracts import Contract

router=APIRouter(prefix='/api/v1/farm/account',tags=['My Farm'])
audit=logging.getLogger('security.audit')
TABLES=('farm_state.farms','farm_state.plots','farm_state.cycles',
        'farm_finance.budget_versions','farm_finance.expenses','farm_finance.inventory_events',
        'farm_finance.sales','farm_finance.payments','farm_finance.payment_reversals',
        'farm_environment.irrigation','farm_environment.observations','farm_environment.damage_events')
MAX_BYTES=2*1024*1024


class SecurityRequest(Contract):
    action:Literal['password','sign_out_all','request_deletion','export']
    password:SecretStr=Field(min_length=12,max_length=128)
    new_password:SecretStr|None=Field(default=None,min_length=12,max_length=128)
    confirm:Literal['password','sign_out_all','request_deletion','export']

    @model_validator(mode='after')
    def consistent(self):
        if self.action!=self.confirm or (self.action=='password')!=(self.new_password is not None):
            raise ValueError('Confirm the selected action')
        if self.password==self.new_password:
            raise ValueError('Choose a different password')
        return self


class SecurityStatus(Contract):
    active_sessions:int
    requested_at:datetime|None


def require_controls(db):
    if not security_available(db):
        raise HTTPException(503,'These controls require the isolated account security upgrade.')


@router.get('/security',response_model=SecurityStatus)
def status(request:Request):
    with connection(request) as db:
        require_controls(db)
        return sql(db,'SELECT * FROM farm_state.account_status()').mappings().one()


def portability(db,owner):
    # Fixed projections, RLS and explicit owner matching. Never materialize photo bytes.
    result={'version':1,'profile':owner,'photos_included':False,'records':{}}
    used=0
    for table in TABLES:
        projection='t.*'
        if table=='farm_environment.observations':
            projection=('id,cycle_id,observed_on,condition,symptoms,notes,follow_up_on,follows_id,'
                        'plant_tag,archived,revision,created_at,updated_at,correction_reason,photo IS NOT NULL AS has_photo')
        order="payment_id" if table.endswith(".payment_reversals") else "id"
        query=f"""SELECT (to_jsonb(r)-'owner_id')::text FROM
            (SELECT {projection} FROM {table} t WHERE owner_id=:owner ORDER BY {order} LIMIT 501) r"""
        values=[]
        for raw in sql(db,query,owner=owner['id']).scalars():
            used+=len(raw.encode())
            if len(values)>=500 or used>MAX_BYTES:
                raise HTTPException(413,'Export too large. Request a scoped copy through support.')
            values.append(raw)
        result['records'][table]=values
    # Retain PostgreSQL numeric literals exactly, without a binary float round trip.
    records=result.pop('records')
    content=json.dumps(result,default=str,ensure_ascii=False)[:-1]+',"records":{'+','.join(
        json.dumps(name)+':['+','.join(rows)+']' for name,rows in records.items())+'}}'
    payload=content.encode()
    if len(payload)>MAX_BYTES:
        raise HTTPException(413,'Export exceeds the private copy limit.')
    return Response(content=payload,media_type='application/json',
                    headers={'Content-Disposition':'attachment; filename="my-farm.json"'})


@router.post('/security',dependencies=[Depends(mutation)])
def action(request:Request,response:Response,item:SecurityRequest):
    with connection(request,snapshot=item.action=='export') as db:
        require_controls(db)
        owner=profile(db)
        rate_limit(request,owner['username'])
        stored=sql(db,'SELECT password_hash FROM farm_state.credential(:name)',name=owner['username']).scalar_one()
        if not matches(item.password.get_secret_value(),stored):
            raise HTTPException(403,'Check your current password.')
        if item.action=='export':
            result=portability(db,owner)
        else:
            replacement=password_hash(item.new_password.get_secret_value()) if item.new_password else None
            if not sql(db,'SELECT farm_state.secure_action(:operation,:stored,CAST(:replacement AS text))',
                       operation=item.action,stored=stored,replacement=replacement).scalar_one():
                raise HTTPException(409,'Session or account changed. Sign in again.')
            if item.action!='request_deletion':
                clear_session(response,request)
            result={'status':'pending_review' if item.action=='request_deletion' else 'signed_out'}
    audit.info('event=%s id=%s result=success',item.action,request.state.request_id)
    return result

