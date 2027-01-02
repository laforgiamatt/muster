"""No network. Simulate a published update and a partial response."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from official import compare, sources, app
from report_official import report

def test_official():
    lines=['v1.7','RAVAGER','YOUR UNIT COSTS','1 model','110 pts','WARGEAR OPTIONS','per Dark lance','5 pts',
           'REALSPACE RAIDERS','2DP','PRIORITY ASSETS','ENHANCEMENTS','Dark Vitality','20 pts',
           'LEADER:EXAMPLE','Labyrinthine Cunning','25 pts','Eye of Spite','15 pts','Crucible of Malediction','15 pts']
    det=next(d for d in app.orders.menu(app.db,'DRU') if d['name']=='Realspace Raiders')
    assert compare(lines,[665],[det])==([],[])
    changed=lines.copy()
    for a,b in [('110 pts','▲ (+5) 115 pts'),('5 pts','10 pts'),('2DP','1DP'),('25 pts','15 pts')]:
        changed[changed.index(a)]=b
    diff,gaps=compare(changed,[665,634],[det])
    assert len(diff)==4 and len(gaps)==1,(diff,gaps)
    try:compare(['Forbidden'],[665],[])
    except ValueError:pass
    else:raise AssertionError('Empty table reported as current')
    for a,b in [(diff,[]),([],gaps),([],[])]:
        failed,_=report({'DRU':dict(changes=a,unavailable=b,units=1,detachments=1)},'test')
        assert failed==bool(a or b)
    page=sources()
    assert 4158 in page['Aeldari'][0] and 634 in page['Drukhari'][0] and 924 in page['Chaos Space Marines'][0]
    print('Official table, coverage, prices, gear, detachment, missing data and reporting passed')


def test_retries():
    from unittest.mock import Mock, patch
    from official import check_source
    browser = Mock()
    result = (['A real difference'], [])
    with patch('official.time.sleep') as wait, patch('official.read') as read, patch('official.compare', return_value=result):
        read.side_effect = [TimeoutError(), TimeoutError(), ['table']]
        assert check_source(browser, 'Thousand Sons', [1], []) == result
        assert [x.args[0] for x in wait.call_args_list] == [5, 30]
        assert browser.new_page.return_value.close.call_count == 3
        read.side_effect = TimeoutError()
        diff, gaps = check_source(browser, 'Thousand Sons', [1], [])
        assert not diff and 'TimeoutError' in gaps[0]
        read.side_effect = None
        read.reset_mock()
        assert check_source(browser, 'Thousand Sons', [1], []) == result
        assert read.call_count == 1

if __name__=='__main__':
    test_official()
    test_retries()
