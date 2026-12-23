# -*- coding: utf-8 -*-
"""界面操作（状态迁移）。

设置界面的加减点、跳点、清空、确认退出；
调平线三步设置；
方案选择界面的翻页与套用；
以及两个界面的按钮分派。

这里只处理"点了按钮之后状态怎么变"，绘制在 ui_screens，读写文件在 storage。
"""

import math

import ball.config as cfg
import ball.geometry as geo
import ball.storage as storage
from ball.control import toggle_mode
from ball.gateway import toast


# ===================== 期望点编辑 =====================

def _clamp_edit(st):
    if st.edit_x < 0:
        st.edit_x = 0
    if st.edit_x > st.img_w:
        st.edit_x = st.img_w
    if st.edit_y < 0:
        st.edit_y = 0
    if st.edit_y > st.img_h:
        st.edit_y = st.img_h


def _write_back(st):
    if 0 <= st.editing_idx < len(st.target_list):
        st.target_list[st.editing_idx] = (st.edit_x, st.edit_y)


def adjust_point(st, name, step):
    if name == "x_minus":
        st.edit_x -= step
    elif name == "x_plus":
        st.edit_x += step
    elif name == "y_minus":
        st.edit_y -= step
    elif name == "y_plus":
        st.edit_y += step
    _clamp_edit(st)
    _write_back(st)


def next_point(st):
    if 0 <= st.editing_idx < len(st.target_list):
        st.target_list[st.editing_idx] = (st.edit_x, st.edit_y)

    if st.editing_idx == -1:
        st.target_list.append((st.edit_x, st.edit_y))
        st.editing_idx = len(st.target_list) - 1
    else:
        if st.editing_idx < len(st.target_list) - 1:
            st.editing_idx += 1
        else:
            st.editing_idx = -1
        if st.editing_idx != -1:
            st.edit_x, st.edit_y = st.target_list[st.editing_idx]

    st.target_idx = st.editing_idx if st.editing_idx != -1 else (len(st.target_list) - 1)
    print("下一步 -> 编辑第%d点" % (st.editing_idx + 1))


def prev_point(st):
    if len(st.target_list) == 0:
        toast(st, "列表为空")
        return
    if st.editing_idx < 0:
        idx = len(st.target_list) - 1
    else:
        idx = st.editing_idx - 1
    if idx < 0:
        idx = 0
    st.editing_idx = idx
    st.target_idx = idx
    st.edit_x, st.edit_y = st.target_list[idx]
    print("上一步 -> 第%d点 (%.2f,%.2f)" % (idx + 1, st.edit_x, st.edit_y))


def clear_all_points(st):
    st.target_list.clear()
    st.editing_idx = -1
    st.target_idx = 0
    st.edit_x = st.img_w / 2.0
    st.edit_y = st.img_h / 2.0
    toast(st, "已清除全部期望点")


def confirm_exit(st):
    st.in_setting = False
    st.target_idx = 0
    if len(st.target_list) > 0:
        st.editing_idx = 0
        # 模式2 由程序自动管理期望点，退出设置时不被预设点覆盖
        if st.work_mode == cfg.MODE_FIXED:
            st.lock_cx, st.lock_cy = st.target_list[0]
    else:
        st.editing_idx = -1
    print("退出设置，共%d个点" % len(st.target_list))


def enter_setting(st):
    st.in_setting = True
    if len(st.target_list) > 0:
        if st.target_idx >= len(st.target_list) or st.target_idx < 0:
            st.target_idx = 0
        st.editing_idx = st.target_idx
        st.edit_x, st.edit_y = st.target_list[st.editing_idx]
    else:
        st.editing_idx = -1
        st.edit_x, st.edit_y = st.lock_cx, st.lock_cy


# ===================== 调平线设置 =====================

def enter_calib(st):
    st.in_calib = True
    st.in_setting = False
    st.calib_step = 0
    print("进入调平线设置")


def adjust_len(st, delta):
    st.line_len_pix = geo.clamp_len(st.line_len_pix + delta)


def adjust_mp(st, delta):
    st.m_per_pix = geo.clamp_mp(st.m_per_pix + delta)


def handle_calib_btn(st, name):
    if name == "len_minus":
        adjust_len(st, -cfg.LEN_STEP)
    elif name == "len_plus":
        adjust_len(st, cfg.LEN_STEP)
    elif name == "mp_minus":
        adjust_mp(st, -cfg.MP_STEP)
    elif name == "mp_plus":
        adjust_mp(st, cfg.MP_STEP)
    elif name == "prev":
        if st.calib_step > 0:
            st.calib_step -= 1
        else:
            st.in_calib = False
            st.in_setting = True
    elif name == "next":
        if st.calib_step < 2:
            st.calib_step += 1
    elif name == "done":
        st.in_calib = False
        st.in_setting = True
        toast(st, "调平线已更新")


def calib_tap_set(st, px, py):
    if st.calib_step == 0:
        st.line_x0 = float(px)
        st.line_y0 = float(py)
        print("设置左端点:(%.1f,%.1f)" % (st.line_x0, st.line_y0))
    elif st.calib_step == 1:
        dxp = px - st.line_x0
        dyp = py - st.line_y0
        if abs(dxp) > 1 or abs(dyp) > 1:
            st.line_theta = math.atan2(dyp, dxp)
            print("设置角度:%.1f°" % math.degrees(st.line_theta))


# ===================== 方案选择 =====================

def enter_scheme_menu(st):
    st.scheme_cache = storage.load(st)
    st.scheme_page = 0
    st.in_scheme = True
    print("进入方案选择，共%d个方案" % len(st.scheme_cache))


def handle_scheme_btn(st, name):
    if name.startswith("row_"):
        i = int(name[4:])
        storage.apply_index(st, st.scheme_page * cfg.SCHEME_ROWS_PER_PAGE + i)
        return

    if name == "prev_page":
        if st.scheme_page > 0:
            st.scheme_page -= 1
    elif name == "next_page":
        total = len(st.scheme_cache)
        pages = (total + cfg.SCHEME_ROWS_PER_PAGE - 1) // cfg.SCHEME_ROWS_PER_PAGE
        if pages < 1:
            pages = 1
        if st.scheme_page < pages - 1:
            st.scheme_page += 1
    elif name == "back":
        st.in_scheme = False


# ===================== 设置界面按钮分派 =====================

def handle_setting_btn(st, name):
    if name in ("x_minus", "x_plus", "y_minus", "y_plus"):
        adjust_point(st, name, cfg.STEP_SINGLE)
    elif name == "prev":
        prev_point(st)
    elif name == "next":
        next_point(st)
    elif name == "clear":
        clear_all_points(st)
    elif name == "save":
        storage.save_current(st)
    elif name == "select":
        enter_scheme_menu(st)
    elif name == "calib":
        enter_calib(st)
    elif name == "mode":
        toggle_mode(st)
    elif name == "confirm":
        confirm_exit(st)