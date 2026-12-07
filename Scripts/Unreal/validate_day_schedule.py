"""RED-first production schedule/data contract, run in Unreal Editor."""
import json,os,traceback
from pathlib import Path
import unreal
R={'complete':False,'pass':False}
try:
    root='/Game/RecordShop/Data/Schedule/'
    week=unreal.load_asset(root+'DA_TemporaryWeek')
    assert week, 'Missing production five-day schedule'
    catalog=json.loads((Path(unreal.Paths.project_dir())/'Scripts/LLM/catalog.json').read_text(encoding='utf8'))
    expected=[[('A',1),('B',1)],[('C',1),('D',1)],[('A',2),('B',2)],[('C',2),('E',1)],[('A',3),('B',3),('F',1)]]
    days=week.get_editor_property('Days');assert len(days)==len(expected)
    observed=[];counts={}
    for day,entries in enumerate(expected,1):
        definition=days[day-1];assert definition.get_editor_property('Day')==day
        visits=definition.get_editor_property('Visits');assert len(visits)==len(entries)
        for order,(visit,(identity,number)) in enumerate(zip(visits,entries),1):
            assert str(visit.get_editor_property('CustomerID'))==identity
            assert visit.get_editor_property('VisitNumber')==number
            assert visit.get_editor_property('Day')==day and visit.get_editor_property('OrderInDay')==order
            assert visit.get_editor_property('CustomerClass'), 'Missing replaceable customer/content reference'
            if identity in 'DEF':
                assert not visit.get_editor_property('IsPlaceholderContent'), identity
                assert visit.get_editor_property('CustomerClass').get_name()==f'BP_Customer{4 + "DEF".index(identity):02d}_C'
            sequence=str(visit.get_editor_property('Narrative').get_editor_property('SequenceID'))
            active=catalog['visits'][sequence]
            assert (active['customer_id'],active['visit_number'],active['day'])==(identity,number,day)
            observed.append({'day':day,'order':order,'customer_id':identity,'visit':number,'sequence':sequence})
            counts.setdefault(identity,[]).append(number)
    assert counts['A']==counts['B']==[1,2,3]
    assert counts['C']==[1,2] and len(counts)==6
    assert [row['sequence'] for row in observed]==list(catalog['visits'])
    assert str(week.get_editor_property('FinalStoryEventID'))=='FinalStoryEvent'
    R.update(visits=observed,repeated_visits=counts)
    R['pass']=True
except Exception:R['fatal']=traceback.format_exc()
R['complete']=True
Path(os.environ['MVP_RESULT']).write_text(json.dumps(R,indent=2,ensure_ascii=False),encoding='utf8')
