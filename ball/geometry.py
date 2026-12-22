# -*- coding: utf-8 -*-
"""调平线几何计算（纯函数，不碰状态，方便单测）。"""

import math

import ball.config as cfg


def right_point(x0, y0, length, theta):
    """调平线右端点坐标。"""
    return (x0 + length * math.cos(theta),
            y0 + length * math.sin(theta))


def length_mm(length_pix, m_per_pix):
    """调平线实际长度(mm)。"""
    return length_pix * m_per_pix


def project(cx, cy, tx, ty, theta):
    """把 (球-期望点) 的位移投影到调平线方向，返回像素值。"""
    return (cx - tx) * math.cos(theta) + (cy - ty) * math.sin(theta)


def px_to_mm(proj_pix, m_per_pix):
    return proj_pix * m_per_pix


def distance(cx, cy, tx, ty):
    dx = cx - tx
    dy = cy - ty
    return (dx * dx + dy * dy) ** 0.5


def clamp_len(v):
    if v < cfg.LEN_MIN:
        return cfg.LEN_MIN
    if v > cfg.LEN_MAX:
        return cfg.LEN_MAX
    return v


def clamp_mp(v):
    if v < cfg.MP_MIN:
        return cfg.MP_MIN
    if v > cfg.MP_MAX:
        return cfg.MP_MAX
    return v