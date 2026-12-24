"""组件样张：把全部组件逐个画在虚化压暗的实拍底上，导出 docs/组件样张/*.jpg（组件清单配图 + 回归检查）。

python3 kit/gallery.py [EP]     # 默认取样片的素材做底；图里的数字全是演示值
"""
import os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from style import W, H, SERIES
from canvas import Canvas
from chrome import ChapterTag, Subtitle, SourceLabel
from media import Footage
from components import (CupStack, BreakEven, CupGrid, Payback, GarmentRow, ParcelGrid, SignalPath, Chips, StackBar, PriceTag, LedgerTable, ProfitPool, DotMatrix, MapArc, Timeline, SliderGauge, CompareTable,
                        CrossSection, QuoteCard, VerdictCard, TitleCard, Headline, CarryTag, GongStage, LiftCrowd, StyleGrid, TurnRings, Columns, SearchMock, TwoSides,
                        Checklist, Branch)
from brand import Hud

T = 6.0     # 截图时刻：所有组件都在 0–4 秒内入场完毕


def cases():
    return {
        '01_ChapterTag': [ChapterTag([dict(no='03', name='生死账', t0=0, t1=99, beats=[('房租吃掉', 0.5), ('客流见顶', 1.5), ('谁先倒下', 2.5), ('还剩多少', None)])])],
        '02_PriceTag': [PriceTag(0.3, 12, '/碗', '示例 · 凉面', x=960, y=480, rolling=True)],
        '03_LedgerTable': [LedgerTable('一家店的月账（演示）', [('营业额', 90000, 0.3), ('房租', -24000, 0.8), ('人工', -30000, 1.3), ('货品', -27000, 1.8)],
                                       total=('月利润', 9000, 2.5), fmt='¥{:,.0f}', note='演示数据 · 非真实统计')],
        '04_ProfitPool': [ProfitPool('一块钱分给了谁（演示）', [('原料', 0.30, 'grey', 0.3, None), ('加工', 0.15, 'grey', 0.8, None),
                                                          ('批发', 0.15, 'grey', 1.3, None), ('门店', 0.40, 'green', 1.8, None)], unit_note='演示数据')],
        '04b_StackBar': [StackBar('一件 ¥100 拆开看（演示）', [('税', 11.5, 'grey', 0.3), ('货本', 39.6, 'green', 0.8), ('员工', 12.3, ('white', 0.9), 1.3),
                                                      ('店面', 8.5, ('white', 0.75), 1.6), ('物流', 3.8, ('white', 0.6), 1.9), ('广告', 2.9, ('white', 0.5), 2.1),
                                                      ('其他', 5.4, ('white', 0.42), 2.3), ('利润', 16.0, 'yellow', 2.6)],
                                  spans=[(1, 7, '营业额 ¥88.5', 0.9)], note='演示数据')],
        '05_DotMatrix': [DotMatrix((6, 20), [(120, 0.3, 'grey'), (18, 1.5, 'red')], label=('每 120 家里 18 家关门（演示）', 2.0))],
        '06_MapArc': [MapArc([('河南', 'green', 0.3, '产区', (-200, 30)), ('广东', 'yellow', 0.8, '销区', (230, 20))],
                             cities=[('广州', 1.0)], arcs=[('河南', '广州', 1.5)], view=(104, 124, 19, 38), box=(460, 170, 1460, 900),
                             title='产区到销区（示意）')],
        '07_Timeline': [Timeline('窗口期（演示）', list(range(2015, 2025)), 0.2, window=(2, 5, 1.5, 'green'), deadline=(7, 3.0, '红利结束'))],
        '08_SliderGauge': [SliderGauge('房租占营业额（演示）', 0, 50, [(0.3, 12), (2.0, 31)], red=(25, '警戒线'), unit='%')],
        '09_CompareTable': [CompareTable(['街边店', '商场店'], [('客流稳定', ['×', '✓'], 0.3), ('房租可控', ['✓', '×'], 0.9),
                                                       ('能涨价', ['×', '×'], 1.5)], title='两种开法（演示）')],
        '10_CrossSection': [CrossSection([('采购', '批量拿货', 0.3), ('加工', '中央厨房', 1.0), ('门店', '出餐', 1.7), ('顾客', '买单', 2.4)],
                                         title='一碗面的链条（示意）')],
        '11_QuoteCard': [QuoteCard('Time is the friend of the wonderful business, the enemy of the mediocre.',
                                   '时间是优秀企业的朋友，平庸企业的敌人。', '沃伦·巴菲特', '伯克希尔·哈撒韦 1989 年致股东信', 0.3, t_zh=1.2)],
        '12_VerdictCard': [VerdictCard([('护城河', 'red', '谁都能开，没有门槛', 0.3), ('定价权', 'yellow', '涨一块，客人就走', 0.9),
                                        ('资本回报', 'green', '投入小，回本快', 1.5), ('现金流', 'green', '现收现付', 2.1)])],
        '13_TitleCard': [TitleCard('看懂「身边的生意」', 0.3, sub='组件样张 · 数字均为演示值', t_sub=0.9)],
        '15_GarmentRow': [GarmentRow([('第 1 季', '20%', 'cream', 0.2, 'red', 0.3), ('第 2 季', '60%', 'cream', 0.6, 'red', 0.8), ('第 3 季', '100%', 'cream', 1.0, 'red', 1.3)],
                                     x=960, y=540, s=130, gap=400, title='要折价处理的比例（演示）', title_dy=66)],
        '16_ParcelGrid': [ParcelGrid([(0, 100, 0.2, 'cream', 0.4), (50, 100, 0.9, 'off', 0.8), (0, 50, 1.8, 'green', 0.6)], x=960, y=480,
                                     label=[('卖出 100 单（演示）', 0.3, 'white'), ('真正卖掉 50 单（演示）', 1.8, 'green')])],
        '17_SignalPath': [SignalPath('起点', '终点', 0.3, 2.0, 60, x=960, y=640, w=1100, title='信号出现在哪里（演示）')],
        '18_Chips': [Chips([('收货', 0.3), ('卖货', 0.8), ('赚差价', 1.3, 'yellow')], x=960, y=420, size=60, arrows=True),
                     Chips([('衣服', 0.5), ('快递', 0.9), ('人工', 1.3)], x=960, y=640, size=60, plus=True)],
        '19_CupStack': [CupStack([dict(name='剩下的', v=8, c='green', t=2.0), dict(name='服务费', v=1, c='grey', t=1.5), dict(name='材料', v=6, c='cream', t=1.0), dict(name='没收到的钱', v=5, c='red', t=0.4, empty=0.8)],
                                 title='一杯 ¥20 的奶茶（演示）', t_in=0.2, spans=[(0, 2, '实收 ¥15', 1.0)], x=800, y=610, h=530)],
        '20_BreakEven': [BreakEven(0.1, 0.4, 1.0, 1.8, cups=400, t_cups=2.5, be_text=lambda b: f'{b:.0f} 杯/天', caption='演示数据')],
        '21_CupGrid': [CupGrid(300, [(0, 300, 0.3, 'cream', 2.5)], y=430, title='今天的第 {n} 杯（演示）', extra=(3.2, 'yellow', '第 301 杯'))],
        '22_Payback': [Payback([('400 杯/天', '演示', 10.6, 0.3, '10.6 个月'), ('300 杯/天', '演示', 36, 1.2, '36 个月')], title='本钱多久收回来（演示）', limit=(36, '合同到期', 3.2))],
        '26_GongStage': [GongStage([(3, '示例甲', 0.5, 'yellow'), (8, '示例乙', 1.0, 'red')], strike=[3.6], t_in=0.2)],
        '27_StyleGrid': [StyleGrid(('1 个款式', 0.2, '3,000 件（演示）', 0.4), ('30 个款式', 0.8, '每款 100 件（演示）', 1.0), 0.8, 1.6, [(15, 2.0)], loss_l=('押错 ¥90,000', 1.8), loss_r=('押错 ¥3,000', 2.2))],
        '28_TurnRings': [TurnRings([('甲', 3, 'white', 0.3, '3 次'), ('乙', 10, 'yellow', 0.8, '10 次')], title='一年转几次（演示）', t_in=0.1)],
        '29_Columns': [Columns([('营收', [('去年', 23, 'white', 0.3, '23'), ('今年', 42, 'green', 0.8, '42')], 48), ('估值', [('去年', 98, 'white', 1.2, '98'), ('今年', 26, 'red', 1.6, '26')], 112)], title='演示数据', arrow=[(1, '−73%', 'red', 2.0)])],
        '30_SearchMock': [SearchMock('wedding dress', 0.2, 1.0, 2.0)],
        '31_TwoSides': [TwoSides([('甲的说法', 'yellow', [('没打招呼就走了', 0.6)], 0.3), ('乙的说法', 'cream', [('双方和平分开', 1.2)], 0.9)], note='演示')],
        '32_Checklist': [Checklist([('货，要停多久？', 0.3), ('钱，是谁先付？', 0.8), ('路，由谁说了算？', 1.3)], title='先问三句话', y=560)],
        '33_Branch': [Branch(('先做 100 件', '试着卖', 0.2), [('卖得好', '马上追加', 'green', 0.8), ('卖不动', '就不再做', 'red', 1.3)], title='演示')],
        '34_LiftCrowd': [LiftCrowd((2, '示例甲', 'red'), 1.0, t_in=0.2)],
        '14_Headline_CarryTag': [Headline('每碗留下 ¥3', 0.3), CarryTag('每碗留下 ¥3（演示）', 0.6),
                                 SourceLabel('示意')],
    }


def main(ep):
    F = Footage(ep); clip = sorted(F.meta)[0]
    bg = Footage.blur_dark(F.frame(clip, 2.0), 0.5)
    sharp = F.frame(clip, 2.0)
    out = os.path.join(SERIES, 'docs', '组件样张'); os.makedirs(out, exist_ok=True)
    hud = Hud(); thumbs = []
    for name, comps in cases().items():
        fr = (sharp if name.startswith('14') else bg).copy()
        cv = Canvas(fr, T)
        for c in comps:
            if isinstance(c, SourceLabel): c.draw(cv, T, 1.0)
            else: c.draw(cv, T)
        if name.startswith('14'):
            Subtitle([('结论切回实拍后，缩成右上小牌', 0, 99)]).draw(cv, T)
        hud.draw(fr, 10.0)
        img = (np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8)[..., ::-1]
        cv2.imwrite(os.path.join(out, name + '.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 86])
        th = cv2.resize(img, (480, 270), interpolation=cv2.INTER_AREA)
        cv2.putText(th, name, (8, 262), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        thumbs.append(th)
    while len(thumbs) % 4: thumbs.append(np.zeros_like(thumbs[0]))
    sheet = np.vstack([np.hstack(thumbs[i:i + 4]) for i in range(0, len(thumbs), 4)])
    cv2.imwrite(os.path.join(out, '_总览.jpg'), sheet, [cv2.IMWRITE_JPEG_QUALITY, 86])
    print(out, len(cases()), 'cases')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(SERIES, '样片_一碗面的账'))
