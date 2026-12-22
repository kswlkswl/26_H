# -*- coding: utf-8 -*-
"""四个界面的绘制：设置 / 调平线 / 方案选择 / 识别 HUD。"""

import ball.config as cfg
import ball.ui_theme as theme


# ===================== 设置界面 =====================
def draw_setting(st, layout, img):
    img.clear()
    theme.draw_center_text(st, img, 4, "【设置界面】", 26, (255, 255, 0))

    idx_show = (st.editing_idx + 1) if st.editing_idx >= 0 else (len(st.target_list) + 1)
    theme.draw_center_text(st, img, 36, "已保存:%d  编辑第%d点"
                           % (len(st.target_list), idx_show), 20)
    theme.draw_center_text(st, img, 60, "当前点:(%.1f, %.1f)" % (st.edit_x, st.edit_y), 20)
    theme.draw_center_text(st, img, 84, "调平线 L=%.1fmm  θ=%.1f°  m/p=%.4f"
                           % (theme.line_len_mm(st), theme.line_deg(st), st.m_per_pix),
                           18, (0, 255, 255))

    b = layout.setting_btns
    theme.draw_btn(img, b["x_minus"], "X-", 26)
    theme.draw_btn(img, b["x_plus"],  "X+", 26)
    theme.draw_btn(img, b["y_minus"], "Y-", 26)
    theme.draw_btn(img, b["y_plus"],  "Y+", 26)

    theme.draw_btn(img, b["prev"],    "上一步",   22, (120, 255, 255))
    theme.draw_btn(img, b["select"],  "选择方案", 22, (255, 220, 120))
    theme.draw_btn(img, b["confirm"], "确认退出", 22, (120, 255, 120))
    theme.draw_btn(img, b["next"],    "下一步",   22)

    theme.draw_btn(img, b["clear"], "清除全部",   22, (255, 120, 120))
    theme.draw_btn(img, b["save"],  "保存为方案", 22, (120, 255, 255))
    theme.draw_btn(img, b["calib"], "设置调平线", 22, (0, 255, 255))

    theme.draw_btn(img, b["mode"], cfg.MODE_NAMES[st.work_mode], 22, (200, 140, 255))
    if st.is_auto():
        theme.draw_center_text(st, img, 208, "模式2：自动忽略预设期望点，丢球3秒重置",
                               18, (200, 140, 255))

    img.draw_circle((int(st.edit_x), int(st.edit_y), int(st.lock_cr)),
                    color=(255, 0, 0), thickness=2)
    theme.draw_calib_line(st, img, (0, 255, 255), 2)
    theme.draw_toast(st, img)


# ===================== 调平线设置界面 =====================
CALIB_TITLES = (
    "第1步/共3步：点击画面设置左端点",
    "第2步/共3步：点击画面设置角度",
    "第3步/共3步：设置长度与 m/p",
)


def draw_calib(st, layout, img):
    img.clear()
    theme.draw_center_text(st, img, 4, "【调平线设置】", 26, (0, 255, 255))
    theme.draw_center_text(st, img, 36, CALIB_TITLES[st.calib_step], 20, (255, 255, 0))
    theme.draw_center_text(st, img, 64, "L=%.1fmm (%.0fpix)  θ=%.1f°  m/p=%.4f"
                           % (theme.line_len_mm(st), st.line_len_pix,
                              theme.line_deg(st), st.m_per_pix),
                           18, (0, 255, 255))
    theme.draw_center_text(st, img, 90, "左端点:(%.0f, %.0f)" % (st.line_x0, st.line_y0),
                           18, (200, 200, 200))

    b = layout.calib_btns
    if st.calib_step < 2:
        theme.draw_center_text(st, img, 130, "在画面上方空白处点击即可修改", 18, (180, 180, 180))
        theme.draw_btn(img, b["next"], "下一步", 24, (120, 255, 120))
    else:
        theme.draw_btn(img, b["len_minus"], "长度 -5", 24)
        theme.draw_btn(img, b["len_plus"],  "长度 +5", 24)
        theme.draw_btn(img, b["mp_minus"],  "m/p -0.001", 24, (180, 180, 255))
        theme.draw_btn(img, b["mp_plus"],   "m/p +0.001", 24, (180, 180, 255))
        theme.draw_btn(img, b["done"], "确认完成", 24, (120, 255, 120))

    theme.draw_btn(img, b["prev"], "上一步", 24, (120, 255, 255))
    theme.draw_calib_line(st, img, (0, 255, 255), 3)
    theme.draw_toast(st, img)


# ===================== 方案选择界面 =====================
def draw_scheme(st, layout, img):
    img.clear()
    theme.draw_center_text(st, img, 8, "【方案选择界面】", 26, (255, 0, 0))

    total = len(st.scheme_cache)
    start = st.scheme_page * cfg.SCHEME_ROWS_PER_PAGE
    for i in range(cfg.SCHEME_ROWS_PER_PAGE):
        r = layout.scheme_row_rect(i)
        idx = start + i
        if idx < total:
            item = st.scheme_cache[idx]
            md = item[3] if len(item) > 3 else cfg.MODE_FIXED
            img.draw_rectangle(r["x1"], r["y1"], r["x2"] - r["x1"], r["y2"] - r["y1"],
                               color=(255, 255, 255), thickness=2)
            label = "%d. %s  (%d点)  模式%d" % (idx + 1, item[0], len(item[1]), md)
            img.draw_string_advanced(r["x1"] + 14, r["y1"] + 12, 22, label,
                                     color=(255, 255, 255))
        else:
            img.draw_rectangle(r["x1"], r["y1"], r["x2"] - r["x1"], r["y2"] - r["y1"],
                               color=(70, 70, 70), thickness=1)

    if total == 0:
        theme.draw_center_text(st, img, 180, "方案文件为空，请先保存方案", 24, (200, 200, 200))

    pages = (total + cfg.SCHEME_ROWS_PER_PAGE - 1) // cfg.SCHEME_ROWS_PER_PAGE
    if pages < 1:
        pages = 1
    theme.draw_center_text(st, img, 392, "第%d/%d页   共%d个方案"
                           % (st.scheme_page + 1, pages, total), 20, (180, 180, 180))

    b = layout.scheme_btns
    theme.draw_btn(img, b["prev_page"], "上一页", 22)
    theme.draw_btn(img, b["back"],      "返回",   22, (120, 255, 120))
    theme.draw_btn(img, b["next_page"], "下一页", 22)
    theme.draw_toast(st, img)


# ===================== 识别界面信息 =====================
def hud_state_text(st, detected):
    if st.waiting_recapture():
        return "【模式2：等待重新捕获期望点】"
    if detected:
        return "【正常识别】"
    return "【未检测到】"


def draw_hud(st, img, dx_mm, state_text):
    info_lines = [
        "FPS:%d" % st.fps,
        "m/p:%.4f mm/pix" % st.m_per_pix,
        "line:L=%.1fmm th=%.1f" % (theme.line_len_mm(st), theme.line_deg(st)),
        "dx:%.2f mm" % dx_mm,
        "mode:%d %s" % (st.work_mode, cfg.MODE_SHORT[st.work_mode]),
        state_text,
    ]
    ypos = 8
    for s in info_lines:
        img.draw_string_advanced(8, ypos, 18, s, color=(255, 255, 255))
        ypos += 21