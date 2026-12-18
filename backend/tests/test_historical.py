"""Synthetic schema fixtures and deterministic analysis; no real download required."""
import sys,importlib.util
from pathlib import Path
from datetime import date,timedelta
import pytest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from import_historical import convert
from mandi_readiness import summarize
from app.services.preprocessing import clean_records,canonical

ROW={'State':'Maharashtra','District':'Pune','Market':'Test market','Commodity':'Tomato','Variety':'Other','Grade':'FAQ','Arrival_Date':date(2024,1,1),'Min_Price':1,'Modal_Price':2,'Max_Price':3}

def test_historical_conversion_and_identity():
    converted=convert(ROW)
    assert converted['arrival_date']=='01/01/2024'
    records,report=clean_records([converted,converted],'INR_PER_QUINTAL')
    assert len(records)==1 and report['duplicates']==1
    assert canonical('Pune')!=canonical('Pune APMC')

@pytest.mark.parametrize('change,reason',[({'min_price':0},'zero_price_review'),({'modal_price':-1},'invalid_price_order'),({'max_price':2000000},'extreme_price_review')])
def test_quarantine(change,reason):
    rows=[{**convert(ROW),**change}]
    accepted,report=clean_records(rows,'INR_PER_QUINTAL')
    assert not accepted and report['quarantine'][0]['reason']==reason

def test_readiness_does_not_mix_grades():
    rows=[dict(commodity='test',market='test',variety='test',grade=g,observed_on=date(2023,1,1)+timedelta(days=i)) for g in ['FAQ','Local'] for i in range(800)]
    series=summarize(rows)
    assert len(series)==2 and all(r['unique_dates']==800 and r['baseline_experiment_candidate'] for r in series)
    assert all(r['validation_window'][1]<r['test_window'][0] for r in series)
