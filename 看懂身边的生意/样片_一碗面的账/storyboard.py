"""样式样片《一碗面的账》分镜数据：章节 → 子节拍 → 旁白句 → 画面类型、组件与参数、素材、来源标注。
所有时刻都是旁白词锚点（T.WT / T.S / T.E），不写死秒数；分镜只调用 kit 组件传参。

| 镜头 | 旁白 | 类型 | 画面 | 组件 |
|---|---|---|---|---|
| 1 | L01 | footage | 凉面摊配料特写 stall_bowls | PriceTag（说到“十二块”出现，跨镜头留到 L02 说完） |
| 2 | L02 | footage | 酱料碗与长柄勺 stall_sauce | （PriceTag 续） |
| 3 | L03 | title | stall_worker 虚化压暗 | TitleCard 系列名 + 演示数据说明 |
| 4 | L04–L08 | infographic | stall_bowls 虚化压暗 | LedgerTable 逐行入账 → 总计 → Headline |
| 5 | L09 | footage | 酱料碗另一时段 stall_ladle | CarryTag（上一幕结论） |
| 6 | L10–L11 | infographic | stall_cucumber 虚化压暗 | MapArc：三省逐个点亮 + 弧线到城市（示意） |
| 7 | L12 | footage | 凉面大盆 stall_tub | — → 片尾 BrandEnding |
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from components import PriceTag, LedgerTable, MapArc, TitleCard, Headline, CarryTag


def build(T, F):
    S, E, WT = T.S, T.E, T.WT
    cut = lambda a, b: (E(a) + S(b)) / 2          # 两句之间的停顿中点下刀
    t_end = T.end + 1.0                           # 最后一句说完留 1 秒，再进片尾

    chapters = [dict(no='00', name='一碗面的账', t0=0.0, t1=1e9, beats=[
        ('一碗十二块', WT('L01', '十二块')),
        ('拆开算账', WT('L04', '算一笔账')),
        ('每碗留三块', WT('L08', '三块')),
        ('粮从哪来', WT('L10', '2023')),
        ('巴芒落点', WT('L12', '巴菲特')),
    ])]

    c1, c2, c3, c4, c5, c6 = cut('L01', 'L02'), cut('L02', 'L03'), cut('L03', 'L04'), cut('L08', 'L09'), cut('L09', 'L10'), cut('L11', 'L12')
    shots = [
        dict(kind='footage', t0=0.0, t1=c1, clip='stall_bowls', at=0.0, label='实拍 · 维基共享资源 驭龙飞车手'),
        dict(kind='footage', t0=c1, t1=c2, clip='stall_sauce', at=0.5, label='实拍 · 维基共享资源 驭龙飞车手'),
        dict(kind='title', t0=c2, t1=c3, clip='stall_worker', at=0.0, dark=0.42,
             comps=[TitleCard('看懂「身边的生意」', WT('L03', '看懂'), sub='样式样片 · 账目为演示用假设数字', t_sub=WT('L03', '演示'), y=470)]),
        dict(kind='infographic', t0=c3, t1=c4, clip='stall_bowls', at=2.0,
             comps=[LedgerTable('一碗凉面的账（每碗）', [
                        ('面条和配菜', 4, WT('L05', '四块')),
                        ('房租分摊', 2.5, WT('L06', '两块五')),
                        ('人工', 2, WT('L07', '两块')),
                        ('水电燃气', 0.5, WT('L07', '五毛')),
                    ], total=('成本合计', 9, WT('L08', '九块')), x=760, y=560, w=860, fmt='¥{:g}',
                    t_in=WT('L04', '算一笔账'), note='演示数据 · 非真实统计'),
                    PriceTag(WT('L01', '十二块'), 12, '/碗', title='售价', x=1530, y=380, scale=0.8, hang=False),
                    Headline('每碗留下 ¥3', WT('L08', '三块'), x=1530, y=640, size=64)]),
        dict(kind='footage', t0=c4, t1=c5, clip='stall_ladle', at=0.5, label='实拍 · 维基共享资源 驭龙飞车手',
             comps=[CarryTag('每碗留下 ¥3（演示）', c4 + 0.3)]),
        dict(kind='infographic', t0=c5, t1=c6, clip='stall_cucumber', at=0.0,
             comps=[MapArc([('黑龙江', 'green', WT('L10', '黑龙江'), '7,788 万吨'),
                            ('河南', 'green', WT('L10', '河南'), '6,624 万吨', (-240, 40)),
                            ('山东', 'green', WT('L10', '山东'), '5,655 万吨', (250, -70))],
                           cities=[('上海', WT('L11', '城里')), ('广州', WT('L11', '面馆'))],
                           arcs=[('河南', '上海', WT('L11', '加工')), ('山东', '上海', WT('L11', '运输')), ('河南', '广州', WT('L11', '批发'))],
                           view=(103, 136, 21, 54), box=(420, 170, 1500, 900),
                           title='2023 年粮食产量前三的省', caption='示意 · 资料：国家统计局（2023）', t_in=WT('L10', '2023'))]),
        dict(kind='footage', t0=c6, t1=t_end, clip='stall_tub', at=0.5, label='实拍 · 维基共享资源 驭龙飞车手'),
    ]
    # 价格牌：说到“十二块”出现，跨过镜头 1、2，一直留到 L02（“这十二块钱……谁的口袋”）说完
    overlays = [PriceTag(WT('L01', '十二块'), 12, '/碗', title='示例 · 凉面', x=1420, y=520, out=c2 - 0.3)]
    return dict(chapters=chapters, shots=shots, end=t_end, overlays=overlays,
                music=dict(file='assets/music/Investigations.mp3', start=0.0,
                           credit='"Investigations" Kevin MacLeod (incompetech.com), CC BY 4.0'))
