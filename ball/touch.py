# -*- coding: utf-8 -*-
"""触摸状态机。

原来嵌在主循环里的一大段触摸处理抽出来，对外只暴露 poll()，
主循环拿到 (pressed, click_release, px, py, new_press) 后按当前界面分派。
press_btn 的解析由外部传入 resolver(px, py)，因为不同界面命中表不同。
"""

import time

import ball.config as cfg


class TouchFSM(object):

    def __init__(self):
        self.down = False
        self.release_cnt = 0
        self.press_x = 0
        self.press_y = 0
        self.press_time = 0
        self.btn = None
        self.hold_used = False
        self.hold_start = 0
        self.hold_last = 0

    def poll(self, now_ms, pts, resolver):
        """处理一帧触摸。

        pts      : touch.read() 的返回值
        resolver : resolver(px, py) -> 按钮名/None，仅在本次按下瞬间调用一次
        返回     : (pressed, click_release, px, py, new_press)
        """
        pressed = bool(pts)
        click_release = False
        new_press = False
        px = 0
        py = 0

        if pressed:
            p = pts[0]
            px, py = p.x, p.y
            self.release_cnt = 0
            if not self.down:
                self.down = True
                new_press = True
                self.press_x = px
                self.press_y = py
                self.press_time = now_ms
                self.hold_used = False
                self.hold_start = now_ms
                self.hold_last = now_ms
                self.btn = resolver(px, py)
        else:
            if self.down:
                self.release_cnt += 1
                if self.release_cnt >= cfg.RELEASE_DEBOUNCE:
                    self.down = False
                    click_release = True
                    self.release_cnt = 0

        return pressed, click_release, px, py, new_press

    # ---------- 长按计时 ----------

    def hold_elapsed(self, now_ms):
        return time.ticks_diff(now_ms, self.hold_start)

    def repeat_ready(self, now_ms):
        return time.ticks_diff(now_ms, self.hold_last) >= cfg.HOLD_INTERVAL

    def mark_repeat(self, now_ms):
        self.hold_last = now_ms

    def side_hold_reached(self, now_ms):
        return time.ticks_diff(now_ms, self.press_time) >= cfg.SIDE_HOLD_MS

    def step_by_hold(self, now_ms, step1, step2, step3):
        """设置界面 XY 长按的步长分档。"""
        elapsed = self.hold_elapsed(now_ms)
        if elapsed < 900:
            return step1
        if elapsed < 1800:
            return step2
        return step3

    def step_by_calib_hold(self, now_ms):
        """调平线界面长按的步长分档。"""
        elapsed = self.hold_elapsed(now_ms)
        for limit, step in cfg.CALIB_HOLD_STEPS:
            if elapsed < limit:
                return step
        return cfg.CALIB_HOLD_STEPS[-1][1]