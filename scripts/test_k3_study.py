"""Synthetic contract tests, no participant data or simulated testimony."""
import json
from decimal import Decimal
import pytest
from k3_study import TASKS,Session,Review,analyze,write_record,export

BASE=dict(version='K3-v1',origin='synthetic',participant='SIM-TEST',session='RUN-TEST',language='mr-IN',
          device='phone',consent='granted',state='closed')
ROW=dict(task='T20',arm='C',start='2026-01-01T10:00:00Z',end='2026-01-01T10:01:00Z',
         status='completed',interactions=3,errors=0,assistance='none',critical=False)


def session(**changes):
    return Session.model_validate({**BASE,'tasks':[ROW],**changes})


def test_registry():
    assert set(TASKS)=={f'T{i:02}' for i in range(1,26)}
    assert all(len(meta)==7 and all(meta) and 0<int(meta[-1])<=5 for meta in TASKS.values())


@pytest.mark.parametrize('change',[dict(origin='genuine'),dict(consent='declined'),dict(consent='withdrawn'),
    dict(participant='name'),dict(phone='unexpected'),dict(tasks=[ROW,ROW]),dict(questionnaire={'Q1':0}),
    dict(probes={'U9':'correct'}),dict(language='other'),dict(tasks=[])])
def test_session_guards(change):
    with pytest.raises(ValueError):
        session(**change)


@pytest.mark.parametrize('change',[dict(task='T26'),dict(arm='C',task='T04'),dict(assistance='takeover'),
    dict(start='2026-01-01T11:00:00Z'),dict(end='2026-01-01T11:00:00'),dict(errors=-1),
    dict(feedback='0000-0000-0000'),dict(notes='test@example.invalid'),dict(notes='18.123456'),
    dict(notes='https://example.invalid'),dict(interactions=True),dict(satisfaction=6)])
def test_task_guards(change):
    with pytest.raises(ValueError):
        session(tasks=[ROW|change])


def test_separation(tmp_path):
    write_record(tmp_path,session())
    with pytest.raises(FileExistsError):
        write_record(tmp_path,session())
    (tmp_path/'RUN-OTHER.json').write_text('{"origin":"genuine"}')
    with pytest.raises(ValueError):
        export(tmp_path)


def test_withdrawal():
    withdrawn=session(consent='withdrawn',session='RUN-STOP',tasks=[],state='stopped')
    result=analyze([session(),withdrawn])
    assert result['participants']==0 and result['overall']['completion']['rate'] is None
    assert result['excluded']==2


def test_missing():
    tasks=[dict(task=f'T{i:02}',arm='B',status=s) for i,s in enumerate(['declined','interrupted','not_attempted'],1)]
    result=analyze([session(tasks=tasks,state='stopped')])
    assert result['overall']['completion']['denominator']==0
    assert result['overall']['seconds']['median'] is None and result['closed']==0
    assert result['questionnaire']['Q1']['missing']==1 and result['expert_agreement']['rate'] is None


def test_paired_and_anonymous(tmp_path):
    failed=ROW|dict(arm='D',status='failed',critical=True,assistance='hint',
                    feedback='FIXTURE_ONLY',issues=[dict(category='privacy',severity='critical',interpretation='TEST_ONLY')])
    write_record(tmp_path,session(tasks=[ROW,failed],probes={'F1':'correct','U1':'incorrect'}))
    write_record(tmp_path,session(session='RUN-MORE',tasks=[ROW|dict(status='partial',
        start='2026-01-02T10:00:00Z',end='2026-01-02T10:01:00Z')]))
    report=export(tmp_path)
    assert report['participants']==1 and report['sessions']==2
    assert report['paired_differences']['CD']['median']==-1
    assert report['finance']['correct']['rate']==1 and report['uncertainty']['correct']['rate']==0
    assert report['overall']['seconds']['median']==60 and report['overall']['interaction_counts']['median']==3
    for key in ('critical','partial','completion','assistance','unassisted'):
        assert report['overall'][key]['rate']==1/3
    assert report['issues']['severity']=={'critical':1}
    assert all(key not in json.dumps(report) for key in ['SIM-','RUN-','FIXTURE_ONLY','TEST_ONLY'])


def test_disagreement():
    def structural_code(code,choice):
        return Review(origin='synthetic',reviewer=code,case='E01',decision=choice,rationale='TEST',source='TEST')
    one=structural_code('REV-AAAA','unassessable')
    two=structural_code('REV-BBBB','partial')
    assert analyze([], [one,two])['expert_agreement']['rate']==0
    with pytest.raises(ValueError):
        analyze([], [one,one])


def test_tied_first_attempt():
    records=[session(tasks=[ROW,ROW|dict(arm='D')]),
             session(session='RUN-MORE',tasks=[ROW|dict(status='failed')])]
    assert analyze(records)['paired_differences']['CD']['n']==0


def test_answer_key():
    cost,qty,price,freight=600,100,10,100
    gross=qty*price
    net=gross-freight
    profit=net-cost
    assert (gross,net,profit,(cost+freight)/qty)==(1000,900,300,7)
    assert round(Decimal(profit)*100/(cost+freight),2)==Decimal('42.86')
    assert 100*11-250==850<net
    assert 90+110-180==20 and 90-100==-10
    assert (1000-700,1000-400,400-700)==(300,600,-300)
    assert 1000*4/0.8==5000

