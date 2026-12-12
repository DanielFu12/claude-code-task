# 素材、数据与配乐出处：样片《一碗面的账》

## 实拍素材（4 个片段，均来自同一条视频）
- 《Making hot and sour cold noodles (20240709)》，作者：驭龙飞车手，Wikimedia Commons，**CC BY 4.0**
  - 页面：https://commons.wikimedia.org/wiki/File:Making_hot_and_sour_cold_noodles_(20240709).webm
  - 用的是 Commons 转码的 1080p 版本，通过官方下载地址获取，没有绕过任何验证。
  - 修改：裁切（去掉冰柜上的品牌贴标）、放大、调色统一；在信息图镜头里做了虚化压暗。
  - 片中署名：右下角「实拍 · 维基共享资源 驭龙飞车手」。
- 每个片段的时间段、裁切框和画质见 `../素材清单.md` 和 `../media.json`。

## 数据
- 国家统计局《国家统计局关于2023年粮食产量数据的公告》（2023-12-11）。详见 `数字出处表.md`。

## 地图
- 省界：Natural Earth 1:10m Admin 1（v5，**公有领域**），https://www.naturalearthdata.com/ 。
- 只画了 3 个相关省份，没有拼全国轮廓（系列 CLAUDE.md C8）；画面标「示意」。

## 配乐
- "Investigations" Kevin MacLeod (incompetech.com)
  Licensed under Creative Commons: By Attribution 4.0 License
  http://creativecommons.org/licenses/by/4.0/
  下载：https://incompetech.com/music/royalty-free/mp3-royaltyfree/Investigations.mp3
- 片尾配乐：`brand/outro_sting.wav`（仓库自有，由 `brand/outro_music.py` 程序生成）。

## 旁白
- 豆包 Seed-TTS 3.0，音色 `multi_male_liufei2_v3_uranus_bigtts`（平台提供的合成音色，不模仿真人；用户 2026-12-12 确认）。
- 语速 1.0，没有变速。

## 品牌
- `brand/logo_baman.png`、`brand.Hud`、`brand/outro.py`：仓库自有品牌资产，原样调用。
