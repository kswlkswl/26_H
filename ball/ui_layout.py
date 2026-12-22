# -*- coding: utf-8 -*-
"""界面布局与命中检测。

把三套界面的按钮矩形集中在一个 Layout 对象里，命中检测按界面分别调用，
主循环不再关心坐标从哪来。
"""

import ball.config as cfg


def _point_in_rect(px, py, r):
    return r["x1"] <= px <= r["x2"] and r["y1"] <= py <= r["y2"]


class Layout(object):

    def __init__(self, img_w, img_h):
        self.img_w = img_w
        self.img_h = img_h
        self.half_w = img_w / 2.0
        self.setting_btns = self._build_setting(img_w, img_h)
        self.scheme_btns = self._build_scheme(img_w, img_h)
        self.calib_btns = self._build_calib(img_w, img_h)

    # ---------- 矩形定义 ----------

    def _build_setting(self, w, h):
        d = {}
        # XY 加减
        d["x_minus"] = {"x1": 40,    "y1": 80,  "x2": 240,   "y2": 136}
        d["x_plus"]  = {"x1": w-240, "y1": 80,  "x2": w-40,  "y2": 136}
        d["y_minus"] = {"x1": 40,    "y1": 142, "x2": 240,   "y2": 198}
        d["y_plus"]  = {"x1": w-240, "y1": 142, "x2": w-40,  "y2": 198}

        margin = 20
        gap = 12
        bw = (w - margin * 2 - gap * 3) // 4
        # 上一步、选择方案、确认退出、下一步
        y1, y2 = 240, 296
        d["prev"]    = {"x1": margin,                 "y1": y1, "x2": margin + bw,             "y2": y2}
        d["select"]  = {"x1": margin + bw + gap,      "y1": y1, "x2": margin + 2 * bw + gap,   "y2": y2}
        d["confirm"] = {"x1": margin + 2*bw + 2*gap,  "y1": y1, "x2": margin + 3 * bw + 2*gap, "y2": y2}
        d["next"]    = {"x1": margin + 3*bw + 3*gap,  "y1": y1, "x2": margin + 4 * bw + 3*gap, "y2": y2}

        # 清除全部、保存为方案、设置调平线
        y1, y2 = 304, 360
        cw = (w - 80 - 24) // 3
        d["clear"] = {"x1": 40,              "y1": y1, "x2": 40 + cw,          "y2": y2}
        d["save"]  = {"x1": 40 + cw + 12,    "y1": y1, "x2": 40 + 2 * cw + 12, "y2": y2}
        d["calib"] = {"x1": 40 + 2*cw + 24,  "y1": y1, "x2": 40 + 3 * cw + 24, "y2": y2}

        # 工作模式切换（模式号随方案一起保存）
        d["mode"]  = {"x1": 40, "y1": 368, "x2": w - 40, "y2": 424}
        return d

    def _build_scheme(self, w, h):
        d = {}
        d["prev_page"] = {"x1": 40,    "y1": 420, "x2": 240,  "y2": 470}
        d["back"]      = {"x1": 300,   "y1": 420, "x2": 500,  "y2": 470}
        d["next_page"] = {"x1": w-240, "y1": 420, "x2": w-40, "y2": 470}
        return d

    def _build_calib(self, w, h):
        d = {}
        d["prev"] = {"x1": 40,      "y1": 410, "x2": 240,  "y2": 466}
        d["next"] = {"x1": w - 240, "y1": 410, "x2": w-40, "y2": 466}
        d["done"] = {"x1": w - 240, "y1": 410, "x2": w-40, "y2": 466}
        d["len_minus"] = {"x1": 40,  "y1": 250, "x2": 380, "y2": 306}
        d["len_plus"]  = {"x1": 420, "y1": 250, "x2": 760, "y2": 306}
        d["mp_minus"]  = {"x1": 40,  "y1": 320, "x2": 380, "y2": 376}
        d["mp_plus"]   = {"x1": 420, "y1": 320, "x2": 760, "y2": 376}
        return d

    def scheme_row_rect(self, i):
        y1 = 56 + i * 56
        return {"x1": 40, "y1": y1, "x2": self.img_w - 40, "y2": y1 + 46}

    # ---------- 命中检测 ----------

    def hit_setting(self, px, py):
        for name, r in self.setting_btns.items():
            if _point_in_rect(px, py, r):
                return name
        return None

    def hit_scheme(self, px, py):
        for i in range(cfg.SCHEME_ROWS_PER_PAGE):
            if _point_in_rect(px, py, self.scheme_row_rect(i)):
                return "row_%d" % i
        for name, r in self.scheme_btns.items():
            if _point_in_rect(px, py, r):
                return name
        return None

    def hit_calib(self, px, py, step):
        if step >= 2:
            for n in ("len_minus", "len_plus", "mp_minus", "mp_plus"):
                if _point_in_rect(px, py, self.calib_btns[n]):
                    return n
            if _point_in_rect(px, py, self.calib_btns["done"]):
                return "done"
        else:
            if _point_in_rect(px, py, self.calib_btns["next"]):
                return "next"
        if _point_in_rect(px, py, self.calib_btns["prev"]):
            return "prev"
        return None