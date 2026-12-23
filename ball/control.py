# -*- coding: utf-8 -*-
"""控制核心：工作模式管理 + 每帧误差计算 + 串口输出。

模式1：预设多点期望坐标（原逻辑，到达后切换下一点）
模式2：连续 LOST_RESET_MS 未识别到小球 -> 重置期望点；
       重置后的第一次识别位置即新期望点；该模式忽略预设期望坐标。
"""

import time

import ball.config as cfg
import ball.geometry as geo
from ball.gateway import send_error, toast


# ===================== 工作模式 =====================

def set_work_mode(st, md):
    """切换工作模式（加载方案、点按钮都走这里）。"""
    if md == cfg.MODE_AUTO:
        st.work_mode = cfg.MODE_AUTO
        st.need_recapture = True          # 进入模式2：先等一次识别来定期望点
        st.last_detect_ms = time.ticks_ms()
    else:
        st.work_mode = cfg.MODE_FIXED
        st.need_recapture = False
    print("工作模式 ->", cfg.MODE_NAMES[st.work_mode])


def toggle_mode(st):
    """设置界面的模式切换按钮。"""
    if st.work_mode == cfg.MODE_FIXED:
        set_work_mode(st, cfg.MODE_AUTO)
        toast(st, "已切换：模式2 丢球3s重置")
    else:
        set_work_mode(st, cfg.MODE_FIXED)
        st.target_idx = 0
        if len(st.target_list) > 0:
            st.lock_cx, st.lock_cy = st.target_list[0]
        toast(st, "已切换：模式1 预设点")


# ===================== 每帧误差 =====================

def compute_error(st, res, detected, uart):
    """根据本帧识别结果算出沿调平线方向的毫米误差并发送。

    res      : 过滤后的识别结果（可能是上一帧的锁存结果）
    detected : 本帧是否真的检测到小球
    返回 dx_mm（未识别且没有历史坐标时为 0.0，不发送）
    """
    if res is None or len(res) < 3:
        return 0.0
    boxes = res[0]
    if len(boxes) == 0:
        print("本帧无检测")
        return 0.0

    x, y, w, h = boxes[0]
    cx = x + w / 2
    cy = y + h / 2
    st.lock_cr = (w + h) / 4

    if st.work_mode == cfg.MODE_AUTO:
        return _compute_auto(st, cx, cy, detected, uart)
    return _compute_fixed(st, cx, cy, uart)


def _compute_auto(st, cx, cy, detected, uart):
    """模式2：期望点由程序自动管理。"""
    now_ms = time.ticks_ms()
    if detected:
        st.last_detect_ms = now_ms
        if st.need_recapture:
            # 重置后的第一次识别位置 = 新期望点
            st.lock_cx = cx
            st.lock_cy = cy
            st.need_recapture = False
            toast(st, "期望点已重置")
            print("模式2：期望点重置为(%.2f,%.2f)" % (st.lock_cx, st.lock_cy))
    else:
        if (not st.need_recapture) and time.ticks_diff(now_ms, st.last_detect_ms) >= cfg.LOST_RESET_MS:
            st.need_recapture = True
            print("模式2：连续3秒未识别到小球，期望点待重置")

    if st.need_recapture:
        # 期望点未重新捕获前输出 0，避免用旧坐标继续控制
        send_error(uart, 0.0)
        print("模式2：等待重新捕获期望点，输出0")
        return 0.0

    # 短暂丢帧（<LOST_RESET_MS）仍用锁存的期望点计算
    proj_pix = geo.project(cx, cy, st.lock_cx, st.lock_cy, st.line_theta)
    dx_mm = geo.px_to_mm(proj_pix, st.m_per_pix)
    send_error(uart, dx_mm)
    print("模式2 cx,cy=%.2f,%.2f  proj=%.2f  dx_mm=%.2f" % (cx, cy, proj_pix, dx_mm))
    return dx_mm


def _compute_fixed(st, cx, cy, uart):
    """模式1：预设多点期望坐标（与拆分前逻辑完全一致）。"""
    if len(st.target_list) > 0:
        if st.target_idx >= len(st.target_list) or st.target_idx < 0:
            st.target_idx = 0
        tx, ty = st.target_list[st.target_idx]
        if geo.distance(cx, cy, tx, ty) < cfg.HIT_THRESHOLD:
            if st.target_idx < len(st.target_list) - 1:
                st.target_idx += 1
                print("到达(%.2f,%.2f)，切换到第 %d 点" % (tx, ty, st.target_idx + 1))
            else:
                if cfg.LOOP_MODE:
                    st.target_idx = 0
                    print("到达最后一点，循环回到第 1 点")
                else:
                    print("到达最后一点，保持不动")
            tx, ty = st.target_list[st.target_idx]
        st.lock_cx = tx
        st.lock_cy = ty
    else:
        tx, ty = st.lock_cx, st.lock_cy

    dx_pix = cx - tx
    dy_pix = cy - ty
    proj_pix = geo.project(cx, cy, tx, ty, st.line_theta)
    dx_mm = geo.px_to_mm(proj_pix, st.m_per_pix)
    send_error(uart, dx_mm)
    print("cx,cy=%.2f,%.2f  dx_pix=%.2f  proj=%.2f  dx_mm=%.2f"
          % (cx, cy, dx_pix, proj_pix, dx_mm))
    return dx_mm