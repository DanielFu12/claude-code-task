"""第 01–04、06 章示例账的核算，以及正文里由公告数字算出来的数（每个假设的依据见 docs/数字出处表.md）。"""
LIST, NET, MAT, FEE = 20, 15, 6, 1                      # 菜单价、实收、材料包材、品牌服务费（元/杯）
RENT, STAFF, UTIL, INVEST, MONTHS = 20000, 6 * 6000, 6000, 360000, 36
AMORT = INVEST / MONTHS
FIX = RENT + STAFF + UTIL + AMORT

def shop(cups, net=NET, fix=FIX):
    left = net - MAT - FEE
    profit = cups * 30 * left - fix
    cash = profit + AMORT
    return dict(每杯剩=left, 平衡线=round(fix / left / 30, 1), 月利润=round(profit), 每杯利润=round(profit / cups / 30, 2),
                月收回=round(cash), 回本月数=round(INVEST / cash, 1) if cash > 0 else None)

if __name__ == '__main__':
    print('固定成本', FIX)
    for c in (400, 350, 300, 250): print(c, '杯', shop(c))
    print('实收 13 元，400 杯', shop(400, 13)); print('房租涨 5000 要多卖', round(5000 / 8 / 30, 1), '杯/天')
    print('300 杯/12 小时：每杯间隔', 12 * 60 / 300, '分钟')
    n = 400 * 30; parts = [LIST - NET, MAT, FEE, FIX / n, shop(400)['每杯利润']]; print('一杯 20 元的去向', parts, sum(parts))
    s = NET * n; print('400 杯时占实收的百分比 人工 %.1f 房租 %.1f 水电 %.1f 摊销 %.1f 材料 %.1f' % tuple(x / s * 100 for x in (STAFF, RENT, UTIL, AMORT, MAT * n)))
    net = 376 / .202
    print('古茗2023 每杯商品销售额 %.2f 实收 %.2f 折合 %.3f 每杯利润 %.2f' % (19213723.3 / 1184648.7, net / 152.1, net / 2466.4, 376 / 152.1))
    print('古茗2025 商品设备占收入 %.1f%% 每杯经调整利润 %.3f' % (10269166 / 12913774 * 100, 2574769 / 1904956.1))
    R = 4331.223; c = dict(材料=1470.479, 员工=1221.590, 房租=273.478 + 247.163, 配送=461.711, 折旧=268.677, 其他=198.312 + 121.767 + 117.773 + 247.784 + 40.344)
    print('奈雪2025 每百元', {k: round(v / R * 100, 1) for k, v in c.items()}, '合计 %.1f' % (sum(c.values()) / R * 100))
    print('奈雪 订单 %+.1f%% 日销 %+.1f%%；2026H1 订单 %+.1f%% 每单 %+.1f 元' % ((313 / 270.5 - 1) * 100, (7.7 / 7.3 - 1) * 100, (286.7 / 296.3 - 1) * 100, 24.3 - 25.7))
    o, cl = 9914 + 9152 + 8382, 652 + 1383 + 933
    print('三家 年初 %d 新开 %d 关闭 %d 关闭/年初 %.1f%%' % (o, 4292 + 3654 + 1159, cl, cl / o * 100))
