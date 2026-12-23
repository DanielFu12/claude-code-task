"""国会图书馆照片：裁掉底片边框和片基编号（不改画面内容），存到 assets/media/，署名写进 credits.json。原图由 work/locget.py 下载。"""
import cv2, json, os
Z = '1916 年，马萨诸塞州福尔里弗 King Philip 纺织厂（后来归伯克希尔）'
T = dict(l_kp_weave=((.03, .035, .97, .95), Z), l_kp_spin=((.03, .035, .97, .95), Z), l_kp_mule=((.03, .035, .97, .95), Z), l_kp_warp=((.03, .035, .985, .95), Z), l_kp_mule2=((.02, .035, .97, .95), Z),
    l_nb_night=((.035, .055, .97, .92), '1941 年，新贝德福德一家纺织厂彻夜开工'), l_nb_fog=((.045, .06, .965, .92), '1941 年，新贝德福德的雾夜'), l_nb_house=((.045, .05, .95, .915), '1941 年，新贝德福德纺织厂旁的工人住宅'),
    l_nb_out=((.045, .065, .965, .945), '1941 年，新贝德福德一家大纺织厂外'), l_nb_out2=((.07, .03, .955, .945), '1941 年，新贝德福德一家大纺织厂外'), l_nb_enter=((.06, .05, .965, .925), '1941 年，新贝德福德，工人走进纺织厂'), l_nb_area=((.055, .07, .945, .92), '约 1939—1941 年，马萨诸塞州工业区（可能是新贝德福德附近）'),
    l_fr_merch=((.03, .10, .93, .95), '1916 年，福尔里弗的纺织厂'), l_fr_mills=((.065, .08, .925, .90), '约 1910 年，福尔里弗的棉纺厂'), l_fr_newold=((.03, .04, .965, .945), '1916 年，福尔里弗的纺织厂'),
    l_nb_run=((.03, .07, .94, .945), '1912 年，新贝德福德，去纺织厂上工的人'), l_nb_home=((.03, .04, .95, .94), '1912 年，新贝德福德，下班回家的人'), l_nb_mule=((.03, .04, .955, .945), '1912 年，新贝德福德一家棉纺厂的车间'), l_nb_noon=((.035, .035, .955, .945), '1911 年，新贝德福德一家纺织厂外'),
    l_us_tick=((.01, .01, .99, .99), '1958 年，华盛顿联合车站售票厅'), l_candy1=((.035, .055, .925, .94), '1951 年，纽约一家糖果店的柜台'), l_candy2=((.10, .045, .97, .965), '1953 年，纽约一家糖果店的柜台'), l_oiltank2=((.035, .07, .955, .75), '1948 年，新泽西的储油罐'), l_oiltank=((.035, .07, .955, .93), '1948 年，新泽西的储油罐'),
    l_om38=((.06, .07, .94, .92), '1938 年，奥马哈街头'), l_om38b=((.06, .06, .94, .92), '1938 年，奥马哈街头'), l_capitol=((0, 0, 1, 1), '美国国会大厦'), l_wall=((0, 0, 1, 1), '纽约华尔街'), l_nyse=((0, 0, 1, 1), '纽约证券交易所交易大厅'), l_walton=((0, 0, 1, 1), '阿肯色州本顿维尔，沃尔顿早年的五分一角店'), l_grocery=((.05, .06, .95, .93), '1938 年，奥马哈一家由住宅改成的杂货店'))
C = json.load(open('assets/media/credits.json')) if os.path.exists('assets/media/credits.json') else {}
for n, (b, cap) in T.items():
    f = f'work/loc/{n}.jpg'
    if not os.path.exists(f): print('缺', n); continue
    im = cv2.imread(f); h, w = im.shape[:2]; im = im[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)]; cv2.imwrite(f'assets/media/{n}.jpg', im, [1, 93]); J = json.load(open(f'work/loc/{n}.json'))
    C[n] = dict(title=J['title'], author=J['creator'], date=J['date'], license='无已知版权限制（美国国会图书馆）', source=J['url'], caption=cap); print(n, im.shape)
json.dump(C, open('assets/media/credits.json', 'w'), ensure_ascii=False, indent=1)
