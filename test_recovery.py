"""Inject read-only tool timeouts. No model calls or production traffic."""
from review_flow import run
from pathlib import Path
import json

def evaluate():
    rows=[]
    for city in ['Ankara','İzmir']:
        reference=run(city,lambda _:True)
        expected=reference[-1]['result']['report']
        for n in [0,1,2]:
            failures=[]
            def inject(step):
                if step=='sql' and len(failures)<n:
                    failures.append(step)
                    raise TimeoutError('injected')
            try:
                events=run(city,lambda _: True,before_tool=inject)
                recovered=events[-1]['result'].get('report')==expected
            except TimeoutError:
                recovered=False
            rows.append(dict(city=city,timeouts=n,report_matches=recovered))
    return rows
def test_recovery():
    assert [x['report_matches'] for x in evaluate()]==[True,True,False]*2
if __name__=='__main__':
    Path('recovery.json').write_text(json.dumps(evaluate(),ensure_ascii=False,indent=2),encoding='utf8')

