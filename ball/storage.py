# -*- coding: utf-8 -*-
"""方案文件读写（/sdcard/schemes.txt）。

文件格式：
    #default=<方案名>            <- 开机要加载的方案，选中方案时自动更新
    # 注释行
    方案名|x1,y1;x2,y2|x0,y0,len_pix,theta_rad,m_per_pix|mode

mode 省略按 1 处理，兼容旧方案文件。
"""

import os

import ball.config as cfg
from ball.control import set_work_mode
from ball.gateway import toast


# ===================== 文件读写 =====================

def ensure_file(st):
    try:
        os.stat(cfg.SCHEME_FILE)
    except OSError:
        st.default_scheme_name = "默认"
        save(st, [["默认",
                   [(st.img_w / 2.0, st.img_h / 2.0)],
                   [st.line_x0, st.line_y0, st.line_len_pix, st.line_theta, st.m_per_pix],
                   cfg.MODE_FIXED]])
        print("已创建方案文件:", cfg.SCHEME_FILE)


def load(st):
    """读取全部方案，同时把 #default= 读进 st。返回 [[name, pts, lp, mode], ...]"""
    schemes = []
    try:
        f = open(cfg.SCHEME_FILE, "r")
        for line in f.readlines():
            line = line.strip()
            if len(line) == 0:
                continue
            if line[0] == "#":
                if line.startswith("#default="):
                    st.default_scheme_name = line[9:].strip()
                continue

            parts = line.split("|")
            if len(parts) < 2:
                continue

            name = parts[0].strip()
            if len(name) == 0:
                name = "未命名"

            pts = []
            for item in parts[1].split(";"):
                item = item.strip()
                if len(item) == 0 or ("," not in item):
                    continue
                ab = item.split(",", 1)
                try:
                    pts.append((float(ab[0]), float(ab[1])))
                except:
                    pass

            lp = None
            if len(parts) >= 3:
                vals = parts[2].split(",")
                if len(vals) >= 5:
                    try:
                        lp = [float(vals[0]), float(vals[1]), float(vals[2]),
                              float(vals[3]), float(vals[4])]
                    except:
                        lp = None

            md = cfg.MODE_FIXED
            if len(parts) >= 4:
                try:
                    md = int(parts[3].strip())
                except:
                    md = cfg.MODE_FIXED
                if md != cfg.MODE_AUTO:
                    md = cfg.MODE_FIXED

            schemes.append([name, pts, lp, md])
        f.close()
    except OSError:
        pass
    except Exception as e:
        print("读取方案文件失败:", e)
    return schemes


def save(st, schemes):
    try:
        f = open(cfg.SCHEME_FILE, "w")
        f.write("#default=%s\n" % st.default_scheme_name)
        f.write("# 方案文件：一行一个方案\n")
        f.write("# 格式： 方案名|x1,y1;x2,y2|x0,y0,len_pix,theta_rad,m_per_pix|mode\n")
        for item in schemes:
            name = item[0]
            pts = item[1]

            s = ""
            for i in range(len(pts)):
                if i > 0:
                    s += ";"
                s += "%.2f,%.2f" % (pts[i][0], pts[i][1])

            lp = item[2] if len(item) > 2 else None
            if lp is None:
                lp = [st.line_x0, st.line_y0, st.line_len_pix, st.line_theta, st.m_per_pix]
            ls = "%.2f,%.2f,%.3f,%.6f,%.6f" % (lp[0], lp[1], lp[2], lp[3], lp[4])

            md = item[3] if len(item) > 3 else cfg.MODE_FIXED
            f.write("%s|%s|%s|%d\n" % (name, s, ls, md))
        f.close()
        return True
    except Exception as e:
        print("写入方案文件失败:", e)
        return False


# ===================== 保存当前设置 =====================

def save_current(st):
    # 模式2 不使用预设期望点，允许无期望点保存
    if len(st.target_list) == 0 and st.work_mode == cfg.MODE_FIXED:
        toast(st, "没有期望点可保存")
        return

    schemes = load(st)
    name = "方案%d" % (len(schemes) + 1)
    pts_copy = []
    for p in st.target_list:
        pts_copy.append((p[0], p[1]))
    lp = [st.line_x0, st.line_y0, st.line_len_pix, st.line_theta, st.m_per_pix]
    schemes.append([name, pts_copy, lp, st.work_mode])

    if save(st, schemes):
        toast(st, "已保存 %s (%d点)" % (name, len(pts_copy)))
    else:
        toast(st, "保存失败")


# ===================== 应用方案 =====================

def apply_data(st, item):
    """把一条方案写进运行时状态（方案选择与开机加载共用）。"""
    pts = item[1]
    lp = item[2] if len(item) > 2 else None
    md = item[3] if len(item) > 3 else cfg.MODE_FIXED

    st.target_list = []
    for p in pts:
        st.target_list.append((p[0], p[1]))
    st.target_idx = 0
    if len(st.target_list) > 0:
        st.editing_idx = 0
        st.lock_cx, st.lock_cy = st.target_list[0]
    else:
        st.editing_idx = -1

    if lp is not None:
        st.line_x0 = lp[0]
        st.line_y0 = lp[1]
        st.line_len_pix = lp[2]
        st.line_theta = lp[3]
        st.m_per_pix = lp[4]

    set_work_mode(st, md)


def apply_index(st, idx):
    if idx < 0 or idx >= len(st.scheme_cache):
        return
    item = st.scheme_cache[idx]
    md = item[3] if len(item) > 3 else cfg.MODE_FIXED
    if len(item[1]) == 0 and md != cfg.MODE_AUTO:
        toast(st, "该方案无有效点")
        return

    apply_data(st, item)

    # 选中的方案记为开机默认方案：
    # 先整份读回（会覆盖 #default），再改默认名，最后写回
    all_schemes = load(st)
    st.default_scheme_name = item[0]
    save(st, all_schemes)

    st.in_scheme = False
    st.in_setting = False
    print("已选择方案：%s 共%d点 模式%d" % (item[0], len(st.target_list), st.work_mode))


def boot_load_default(st):
    """开机加载默认方案：优先 #default 指向的方案，找不到就用第一个。"""
    schemes = load(st)
    item = None
    for it in schemes:
        if it[0] == st.default_scheme_name:
            item = it
            break
    if item is None and len(schemes) > 0:
        item = schemes[0]
    if item is None:
        print("方案文件为空，使用默认参数")
        return

    apply_data(st, item)
    print("开机加载默认方案：%s (%d点) %s"
          % (item[0], len(st.target_list), cfg.MODE_NAMES[st.work_mode]))