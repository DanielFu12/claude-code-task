# 03 · 查理·芒格：多元思维的智慧人生

- 竖屏成片：`查理·芒格：多元思维的智慧人生（竖屏）.mp4`（1080×1920 · 30fps · 约 4:35 · H.264 CRF 24 `-tune grain` + AAC 192k），`./build_r.sh` 生成
- 脚本：`脚本.md`（由 `src/shots.py` 生成，不要手改）。57 个镜头，10 章 + 片尾
- 形式与版式：按 `投资大师列传/制作规范.md`，代码以第 02 集为模板
- 品牌：**MastersTao**（右上角官方 logo、底部关注语胶囊、MastersTao 品牌片尾）

## 画面素材：真实照片（不用 AI 生成）

与第 02 集相同，全部用 **Wikimedia Commons 上的公有领域 / 自由授权照片**（`assets/*.jpg`，1280 宽，JPEG q88），来源清单见 `assets/credits.json`，重新下载：`python3 src/assets.py`。

- 不用芒格、巴菲特本人的照片，也不用能看清面部、容易被误认成他们的陌生人像；
- 照片是「时代 / 场景示意」：例如 `grocery` 是 1930 年代阿拉巴马的杂货店（不是巴菲特祖父的店），`arena` 是 2025 年伯克希尔股东大会的会场（字幕讲的是 2023 年那一次），`boardroom` 与 `office1960s` 用同一张 1960 年前后的办公室照片；
- 与第 02 集共用 6 张：`aaf1943`、`dinner`、`stamp`、`almanack`、`study`、`books`。

**署名要求**：CC BY / CC BY-SA 的图发布时需要署名，建议放在视频简介里：「部分画面来自 Wikimedia Commons：Seattle Municipal Archives（CC BY 2.0）、Sheila Sund（CC BY 2.0）、PattayaPatrol（CC BY-SA 4.0）、Андрей Романенко（CC BY-SA 4.0）、JoachimKohler-HB（CC BY-SA 4.0）、Pocahontas Smith（CC BY-SA 4.0）、Ken Lund（CC BY-SA 2.0）、w_lemay（CC BY-SA 2.0）、Tracie Hall（CC BY-SA 2.0）、Richard Masoner / Cyclelicious（CC BY-SA 2.0）、Javier Vieras（CC BY 2.0）、Pixzen（CC BY 3.0）、Mannequin-（CC BY 2.0）、Harrison Keely（CC BY 4.0）」。

| 画面 | 来源 | 授权 | 作者 |
|---|---|---|---|
| `aaf1943` | [36th Bomb Squadron Fort Glenn AAF June 1942](https://commons.wikimedia.org/wiki/File:36th_Bomb_Squadron_Fort_Glenn_AAF_June_1942.jpg) | Public domain | United States Army Air Forces |
| `almanack` | [Old books on bookshelf. (Unsplash)](https://commons.wikimedia.org/wiki/File:Old_books_on_bookshelf._(Unsplash).jpg) | CC0 | Clem Onojeghuo clemono2 |
| `arena` | [Berkshire Hathaway Annual Meeting 2025](https://commons.wikimedia.org/wiki/File:Berkshire_Hathaway_Annual_Meeting_2025.jpg) | CC0 | Good-investing |
| `boardroom` | [Seattle - City credit union office, circa 1960 (51856869403)](https://commons.wikimedia.org/wiki/File:Seattle_-_City_credit_union_office,_circa_1960_(51856869403).jpg) | CC BY 2.0 | Seattle Municipal Archives from Seattle, WA |
| `books` | [Bookshelf (Unsplash)](https://commons.wikimedia.org/wiki/File:Bookshelf_(Unsplash).jpg) | CC0 | kazuend kazuend |
| `caltech` | [Faculty Club Caltech 1923](https://commons.wikimedia.org/wiki/File:Faculty_Club_Caltech_1923.png) | Public domain | 佚名 |
| `campus_ucsb` | [The University of California, Santa Barbara, California LCCN2013632020](https://commons.wikimedia.org/wiki/File:The_University_of_California,_Santa_Barbara,_California_LCCN2013632020.tif) | Public domain | Carol M. Highsmith |
| `candy` | [Life is like a box of chocolates (30010653303)](https://commons.wikimedia.org/wiki/File:Life_is_like_a_box_of_chocolates_(30010653303).jpg) | CC BY 2.0 | Sheila Sund from Salem, United States |
| `coke` | [DSCF1079 A cozy vintage shop interior filled with glass bottles wooden](https://commons.wikimedia.org/wiki/File:DSCF1079_A_cozy_vintage_shop_interior_filled_with_glass_bottles_wooden_cabinets_and_retro_soda_signs_-_evoking_a_nostalgic_corner_store_from_another_era.jpg) | CC BY-SA 4.0 | PattayaPatrol |
| `costco` | [Maxima supermarket in Jelgava - the interior 02](https://commons.wikimedia.org/wiki/File:Maxima_supermarket_in_Jelgava_-_the_interior_02.jpg) | CC BY-SA 4.0 | Андрей Романенко |
| `dinner` | [1959 - Plain and Fancy Diner](https://commons.wikimedia.org/wiki/File:1959_-_Plain_and_Fancy_Diner.jpg) | Public domain | 佚名 |
| `ecommerce` | [Paketzentrum Frauenfeld](https://commons.wikimedia.org/wiki/File:Paketzentrum_Frauenfeld.jpg) | CC BY-SA 4.0 | JoachimKohler-HB |
| `eye` | [Slit Lamp far back](https://commons.wikimedia.org/wiki/File:Slit_Lamp_far_back.jpg) | CC BY-SA 4.0 | Pocahontas Smith |
| `grocery` | [General store interior Alabama Walker Evans](https://commons.wikimedia.org/wiki/File:General_store_interior_Alabama_Walker_Evans.jpg) | Public domain | Walker Evans |
| `harvard` | [Langdell Hall, Harvard Law School, Cambridge, MA - IMG 5626](https://commons.wikimedia.org/wiki/File:Langdell_Hall,_Harvard_Law_School,_Cambridge,_MA_-_IMG_5626.JPG) | Public domain | Daderot |
| `harvard_hall` | [Harvard Class Day Exercises, Seniors entering Sanders Theatre, Memoria](https://commons.wikimedia.org/wiki/File:Harvard_Class_Day_Exercises,_Seniors_entering_Sanders_Theatre,_Memorial_Hall,_Cambridge,_Mass_(NYPL_b12647398-68835).tiff) | Public domain | Detroit Publishing Company |
| `hospital1950s` | [Newcastle Australia Womens Ward, 1950s](https://commons.wikimedia.org/wiki/File:Newcastle_Australia_Womens_Ward,_1950s.jpg) | Public domain | 佚名 |
| `la1950` | [Downtown Pasadena, California (14537943773)](https://commons.wikimedia.org/wiki/File:Downtown_Pasadena,_California_(14537943773).jpg) | CC BY-SA 2.0 | Ken Lund from Reno, Nevada, USA |
| `law1962` | [Wolf Law Library books](https://commons.wikimedia.org/wiki/File:Wolf_Law_Library_books.jpg) | Public domain | Jrcla2 |
| `library_old` | [StateLibQld 1 48900 Reading room at the John Oxley Library, Brisbane, ](https://commons.wikimedia.org/wiki/File:StateLibQld_1_48900_Reading_room_at_the_John_Oxley_Library,_Brisbane,_1934.jpg) | Public domain | Contributor(s): Sunday Mail (Brisbane, Qld.) |
| `michigan` | [Law Quadrangle, University of Michigan, University Avenue and State St](https://commons.wikimedia.org/wiki/File:Law_Quadrangle,_University_of_Michigan,_University_Avenue_and_State_Street,_Ann_Arbor,_MI_-_54381402138.jpg) | CC BY-SA 2.0 | w_lemay |
| `ocean` | [Sunrise - Rancho Palos Verdes, California](https://commons.wikimedia.org/wiki/File:Sunrise_-_Rancho_Palos_Verdes,_California.jpg) | CC BY-SA 2.0 | Tracie Hall |
| `office1960s` | [Seattle - City credit union office, circa 1960 (51856869403)](https://commons.wikimedia.org/wiki/File:Seattle_-_City_credit_union_office,_circa_1960_(51856869403).jpg) | CC BY 2.0 | Seattle Municipal Archives from Seattle, WA |
| `oilfield` | [Pump Jack at the Lost Hills Oil Field In Central California](https://commons.wikimedia.org/wiki/File:Pump_Jack_at_the_Lost_Hills_Oil_Field_In_Central_California.jpg) | CC BY-SA 2.0 | Richard Masoner / Cyclelicious |
| `omaha1920s` | [Warehouse district street scene. Omaha - NARA - 283718](https://commons.wikimedia.org/wiki/File:Warehouse_district_street_scene._Omaha_-_NARA_-_283718.jpg) | Public domain | 佚名 or not provided |
| `pasadena` | [Old Pasadena, Pasadena, California (14494698866)](https://commons.wikimedia.org/wiki/File:Old_Pasadena,_Pasadena,_California_(14494698866).jpg) | CC BY-SA 2.0 | Ken Lund from Reno, Nevada, USA |
| `rain_street` | [Rainy night in Santiago](https://commons.wikimedia.org/wiki/File:Rainy_night_in_Santiago.jpg) | CC BY 2.0 | Javier Vieras |
| `santabarbara` | [Harbor Dusk (155789235)](https://commons.wikimedia.org/wiki/File:Harbor_Dusk_(155789235).jpeg) | CC BY 3.0 | Pixzen |
| `stamp` | [Old book - Basking Ridge Historical Society](https://commons.wikimedia.org/wiki/File:Old_book_-_Basking_Ridge_Historical_Society.jpg) | CC BY 2.0 | Mannequin- from Basking Ridge, NJ, USA |
| `study` | [Abbotsford House Study Room](https://commons.wikimedia.org/wiki/File:Abbotsford_House_Study_Room.jpg) | CC0 | Michael D Beckwith |
| `supermarket` | [Aldi Süd supermarket checkout lanes in Franklin, North Carolina, US 15](https://commons.wikimedia.org/wiki/File:Aldi_S%C3%BCd_supermarket_checkout_lanes_in_Franklin,_North_Carolina,_US_15.jpg) | CC BY 4.0 | Harrison Keely |
| `usc` | [USC Bovard Auditorium at sunset](https://commons.wikimedia.org/wiki/File:USC_Bovard_Auditorium_at_sunset.jpg) | CC0 | EEJCC |

## 音乐与卡点（`src/music_r.py`）

- 参照片配乐 `assets/music/ref_bgm.m4a`（用户已获使用授权）。拼接 `SEGS = [(0, 171.93), (107.0, 213.2)]`，接缝两边都是重拍，全片约 4:35
- 各章起点（重拍）：序章 0 · 奥马哈少年 16.5 · 从军与哈佛 33.0 · 至暗时刻 55.1 · 遇见巴菲特 76.5 · 从烟蒂到伟大企业 100.6 · 多元思维模型 148.5 · 芒格的错误清单 189.1 · 落幕 218.3 · 尾声 241.1 · 片尾 257.2（logo 263.7，文字 266.5）
- 镜头 3.4–6.6 秒，平均约 4.6 秒，没有短于阅读需要 85% 的镜头
- 大落点：遇见巴菲特、从烟蒂到伟大企业、多元思维模型、尾声；「至暗时刻」压暗、章尾回暖；错误清单压暗收窄
- 关注语：约 51.5s，收尾 232.0s（带「更多投资大师 · 主页合集」）

## 发布前

- `脚本.md` 第四节 36 条待核实事项逐条核对（重点：第 20 条比亚迪「一度增值超过三十倍」、第 25 条贝尔里奇石油的金额、第 26 条沃尔玛的说法）
- 在视频简介里补上 CC BY / CC BY-SA 图片的署名

## 重新生成

```bash
./build_r.sh
```

出单帧：

```bash
TL=r python3 src/render_v.py still <镜头号> <镜头内秒数> out.png
```
