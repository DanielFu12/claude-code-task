"""从新闻照片里裁出只含本人的部分，免得旁白讲到某人时画面里还有别人的正脸。"""
from PIL import Image
D = 'assets/media/'
for a, b, (x0, y0, x1, y1) in [('c_i_tef_lathe2', 'c_i_stef_lathe2', (.505, .0, .925, 1)), ('c_i_iscar_mach', 'c_i_sign', (.004, .0, .205, .56)), ('c_i_tef_lobby', 'c_i_stef_lobby', (.0, .0, .46, 1))]:
    m = Image.open(D + a + '.jpg').convert('RGB'); W, H = m.size; m = m.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))); m.save(D + b + '.jpg', quality=95); print(b, m.size)
Image.open(D + 'c_t_lathe_tool.jpg').convert('RGB').rotate(180).save(D + 'lathe_tool_r.jpg', quality=95)      # 转 180 度，刀片落在画面右侧，左侧留给文字
