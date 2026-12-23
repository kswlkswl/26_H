# -*- coding: utf-8 -*-
"""应用装配与主循环。

主循环只做一件事：反复调用 step()（一帧）。把单帧处理拆出来后，
既方便在 PC 上用桩测试跑界面流程，也让主循环本身短到一眼能看完。
"""

import gc
import time

import ball.actions as act
import ball.config as cfg
import ball.control as control
import ball.storage as storage
import ball.ui_screens as screens
import ball.ui_theme as theme
from ball.gateway import open_uart, toast
from ball.state import AppState
from ball.touch import TouchFSM
from ball.ui_layout import Layout
from ball.vision import Detector


def _no_btn(px, py):
    return None


def run():
    from libs.PipeLine import PipeLine
    from libs.Utils import ScopedTiming
    from machine import TOUCH

    # ---------- 硬件 ----------
    touch = TOUCH(0)
    uart = open_uart()

    pl = PipeLine(rgb888p_size=cfg.RGB888P_SIZE,
                  display_mode=cfg.DISPLAY_MODE,
                  display_size=cfg.DISPLAY_SIZE)
    pl.create()
    display_size = pl.get_display_size()

    # ---------- 运行时状态 ----------
    st = AppState(display_size[0], display_size[1])
    layout = Layout(st.img_w, st.img_h)
    fsm = TouchFSM()

    storage.ensure_file(st)
    storage.boot_load_default(st)      # 开机读取默认方案（期望点 + 调平线 + 模式）

    det = Detector(display_size)
    det.setup()

    try:
        while True:
            step(st, layout, fsm, pl, det, touch, uart, ScopedTiming)
    except KeyboardInterrupt:
        print("\n停止程序")
    finally:
        det.deinit()
        pl.destroy()


def step(st, layout, fsm, pl, det, touch, uart, ScopedTiming):
    """处理一帧。界面分支里 return 即相当于原来的 continue。"""
    now = time.ticks_ms()
    st.fps_count += 1
    if time.ticks_diff(now, st.fps_last) >= 1000:
        st.fps = st.fps_count
        st.fps_count = 0
        st.fps_last = now
        print("FPS:", st.fps)

    with ScopedTiming("total", 1):
        now = time.ticks_ms()
        pts = touch.read()

        # 本次按下可能落在哪个按钮上：按当前界面选命中表
        if st.in_scheme:
            resolver = layout.hit_scheme
        elif st.in_calib:
            resolver = lambda px, py: layout.hit_calib(px, py, st.calib_step)
        elif st.in_setting:
            resolver = layout.hit_setting
        else:
            resolver = _no_btn

        pressed, click_release, px, py, new_press = fsm.poll(now, pts, resolver)

        # 按下瞬间立即响应（XY 与调平线加减键）
        if new_press:
            if st.in_calib:
                if fsm.btn in ("len_minus", "len_plus", "mp_minus", "mp_plus"):
                    act.handle_calib_btn(st, fsm.btn)
            elif st.in_setting:
                if fsm.btn in ("x_minus", "x_plus", "y_minus", "y_plus"):
                    act.handle_setting_btn(st, fsm.btn)

        # ---------- 方案选择界面 ----------
        if st.in_scheme:
            screens.draw_scheme(st, layout, pl.osd_img)
            if click_release:
                if fsm.btn is not None:
                    act.handle_scheme_btn(st, fsm.btn)
                fsm.btn = None
            pl.show_image()
            gc.collect()
            return

        # ---------- 调平线设置界面 ----------
        if st.in_calib:
            screens.draw_calib(st, layout, pl.osd_img)
            # 长按连续调长度 / m-p
            if pressed and fsm.btn in ("len_minus", "len_plus", "mp_minus", "mp_plus"):
                if fsm.hold_elapsed(now) >= cfg.HOLD_DELAY and fsm.repeat_ready(now):
                    step_px = fsm.step_by_calib_hold(now)
                    if fsm.btn == "len_minus":
                        act.adjust_len(st, -step_px)
                    elif fsm.btn == "len_plus":
                        act.adjust_len(st, step_px)
                    elif fsm.btn == "mp_minus":
                        act.adjust_mp(st, -cfg.MP_STEP * step_px / 5)
                    elif fsm.btn == "mp_plus":
                        act.adjust_mp(st, cfg.MP_STEP * step_px / 5)
                    fsm.mark_repeat(now)
            if click_release:
                if fsm.btn is not None:
                    act.handle_calib_btn(st, fsm.btn)
                else:
                    # 未点按钮：第1/2步用点击位置设置
                    if st.calib_step in (0, 1) and fsm.press_y < 400:
                        act.calib_tap_set(st, fsm.press_x, fsm.press_y)
                fsm.btn = None
            pl.show_image()
            gc.collect()
            return

        # ---------- 设置界面 ----------
        if st.in_setting:
            screens.draw_setting(st, layout, pl.osd_img)
            if pressed and fsm.btn in ("x_minus", "x_plus", "y_minus", "y_plus"):
                if fsm.hold_elapsed(now) >= cfg.HOLD_DELAY and fsm.repeat_ready(now):
                    hold_step = fsm.step_by_hold(now, cfg.HOLD_STEP1,
                                                 cfg.HOLD_STEP2, cfg.HOLD_STEP3)
                    act.adjust_point(st, fsm.btn, hold_step)
                    fsm.mark_repeat(now)
            if click_release:
                if fsm.btn in ("prev", "next", "confirm", "clear",
                               "save", "select", "calib", "mode"):
                    act.handle_setting_btn(st, fsm.btn)
                fsm.btn = None
            pl.show_image()
            gc.collect()
            return

        # ---------- 识别 ----------
        frame = pl.get_frame()
        res = det.run(frame)
        dx_mm = control.compute_error(st, res, det.detect_ok, uart)
        det.draw(res, pl.osd_img)

        # 期望点圆圈（模式2 等待重捕期间不画，避免误读旧期望点）
        if st.work_mode == cfg.MODE_FIXED or not st.need_recapture:
            pl.osd_img.draw_circle((int(st.lock_cx), int(st.lock_cy), 1),
                                   color=(0, 0, 0), thickness=2)
        theme.draw_calib_line(st, pl.osd_img, (0, 255, 255), 2)
        screens.draw_hud(st, pl.osd_img, dx_mm, screens.hud_state_text(st, det.detect_ok))

        # 长按：左半边锁球 / 右半边进设置
        if pressed and (not fsm.hold_used):
            if fsm.side_hold_reached(now):
                fsm.hold_used = True
                if fsm.press_x < layout.half_w:
                    if st.work_mode == cfg.MODE_AUTO:
                        # 模式2 自动管理期望点，忽略手动锁定
                        toast(st, "模式2自动管理期望点，已忽略手动锁定")
                        print("模式2 忽略左半边长按锁定")
                    elif res is not None and len(res[0]) > 0:
                        x, y, w, h = res[0][0]
                        st.lock_cx = x + w / 2
                        st.lock_cy = y + h / 2
                        st.lock_cr = (w + h) / 4
                        print("左半边长按，锁定小球：(%.2f,%.2f)" % (st.lock_cx, st.lock_cy))
                    else:
                        print("左半边长按，但当前无目标")
                else:
                    act.enter_setting(st)
                    fsm.btn = None
                    print("右半边长按，进入设置界面")

        if click_release:
            fsm.btn = None

        pl.show_image()
        gc.collect()