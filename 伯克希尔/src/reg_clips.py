"""素材登记：从 archive.org 元数据取题名、年份、授权，写进 assets/media/ia_clips.json"""
import json, sys, urllib.request, urllib.parse, concurrent.futures as cf
sys.path.insert(0, 'src'); from prep import REMOTE
from edit import all_refs
IDS = dict(bf_bulb='LightBulbroyaltyFreeStockVideo/x.mp4', bf_typ3='Typewriter-SlowMotionSideShot/x.mp4', voa_phone='33527/33527.mp4', tx48='HowTexti1948/HowTexti1948.mpeg', tx24='Californ1924/Californ1924.mpeg', valley='ValleyTo1940/ValleyTo1940.mpeg', cokeAR='coca_cola_arabic/coca_cola_arabic.mpeg', news50='NewspaperSto/NewspaperSto.mpeg', bank47='Usingthe1947/Usingthe1947.mpeg',
    parNO='Paradeof1941/Paradeof1941.mpeg', mkt06='TripDown1905/TripDown1905.mpeg', rest46='Restaura1946/01032.MPG', thrift1='American1962/American1962.mpeg', thrift2='American1962_2/American1962_2.mpeg', bldhw='Building1948/Building1948.mpeg', midw='MidwestH1952_2/MidwestH1952_2.mpeg',
    magic='612Magic1958/612Magic1958.mpeg', tele46='Telephon1946/Telephon1946.mpeg', shoe2='story_of_shoes_2/story_of_shoes_2.mpeg', choc='great_american_chocolate_factory/great_american_chocolate_factory.ogv', super58='BehindTheScenesAtTheSupermarket/BehindTheScenesAtTheSupermarket.m4v',
    money47='WhatIsMo1947/WhatIsMo1947.mpeg', credit='wise_use_of_credit/wise_use_of_credit.mpeg', metro='MontrealMetro3/3 Lasalle Station.mp4', blinds='WindowBlinds/WindowBlinds.mp4', plane65='PlaneTal1965/PlaneTal1965.mpeg', garden='GardenWiseA/GardenWiseA.mpeg', flw8='IMB_SF_C8/IMB_SF_C8.mpg', flw9='IMB_SF_C9/IMB_SF_C9.mpg',
    daff='Stock_Footage_of_Daffodil_Blooming/Daffodil PhotoJPEG.mov', boat='4kfreestockfootageboatfloatinginthesea/4k free stock footage boat floating in the sea.mp4', **REMOTE)
YEAR = dict(tx48='1948', tx24='1924', valley='1940', news50='1950', bank47='1947', parNO='1941', mkt06='1906', rest46='1946', super58='1958', money47='1947', thrift1='1962', thrift2='1962')
def g(n):
    i, f = IDS[n].split('/', 1); d = json.load(urllib.request.urlopen('https://archive.org/metadata/' + i + '/metadata', timeout=40)).get('result', {})
    return n, dict(id=i, file=urllib.parse.unquote(f), title=d.get('title'), creator=d.get('creator') or '', year=YEAR.get(n) or str(d.get('date') or d.get('year') or '')[:4], license=d.get('licenseurl') or d.get('rights') or '', url='https://archive.org/details/' + i)
F = 'assets/media/ia_clips.json'; M = json.load(open(F)); U = sorted({r.split('@')[0] for r in all_refs()})
with cf.ThreadPoolExecutor(6) as ex:
    for n, v in ex.map(g, [n for n in U if n in IDS]): M[n] = {**v, **({'license_note': M[n]['license_note']} if 'license_note' in M.get(n, {}) else {})}
json.dump(M, open(F, 'w'), ensure_ascii=False, indent=1)
for n in U: v = M.get(n, {}); print(n, v.get('year'), '|', v.get('title'), '|', v.get('license') or '!! 无授权')
