# -*- coding: utf-8 -*-
"""绘制基础件：文字、按钮、调平线、提示条。

只依赖 st（取画面宽度、调平线参数、提示信息），不涉及业务逻辑。
"""

import math
import time

import ball.geometry as geo


def text_width(s, size):
    w = 0
    for c in s:
        if ord(c) < 128:
            w += int(size * 0.55)
        else:
            w += size
    return w


def draw_btn(img, r, label, size=24, color=(255, 255, 255)):
    img.draw_rectangle(r["x1"], r["y1"], r["x2"] - r["x1"], r["y2"] - r["y1"],
                       color=color, thickness=2)
    tw = text_width(label, size)
    tx = (r["x1"] + r["x2"]) // 2 - tw // 2
    ty = (r["y1"] + r["y2"]) // 2 - size // 2
    img.draw_string_advanced(tx, ty, size, label, color=color)


def draw_center_text(st, img, y, s, size=26, color=(255, 255, 255)):
    tw = text_width(s, size)
    img.draw_string_advanced((st.img_w - tw) // 2, y, size, s, color=color)


def draw_line_safe(img, x0, y0, x1, y1, color=(0, 255, 255), thickness=2):
    try:
        img.draw_line(int(x0), int(y0), int(x1), int(y1),
                      color=color, thickness=thickness)
    except Exception:
        n = int(abs(x1 - x0) + abs(y1 - y0))
        if n < 1:
            n = 1
        for i in range(n + 1):
            t = i / n
            img.draw_circle((int(x0 + (x1 - x0) * t),
                             int(y0 + (y1 - y0) * t), thickness),
                            color=color, thickness=1)


def draw_calib_line(st, img, color=(0, 255, 255), thickness=3):
    x1, y1 = geo.right_point(st.line_x0, st.line_y0, st.line_len_pix, st.line_theta)
    draw_line_safe(img, st.line_x0, st.line_y0, x1, y1,
                   color=color, thickness=thickness)
    # 左端点
    img.draw_circle((int(st.line_x0), int(st.line_y0), 5),
                    color=(255, 0, 255), thickness=2)
    # 右端点
    img.draw_circle((int(x1), int(y1), 4), color=(255, 0, 255), thickness=2)


def draw_toast(st, img):
    if st.toast_msg == "":
        return
    if time.ticks_diff(time.ticks_ms(), st.toast_until) >= 0:
        return
    tw = text_width(st.toast_msg, 22) + 24
    x1 = (st.img_w - tw) // 2
    img.draw_rectangle(x1, 430, tw, 36, color=(255, 255, 0), thickness=2)
    img.draw_string_advanced(x1 + 12, 438, 22, st.toast_msg, color=(255, 255, 0))


def line_len_mm(st):
    return geo.length_mm(st.line_len_pix, st.m_per_pix)


def line_deg(st):
    return math.degrees(st.line_theta)