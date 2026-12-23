# -*- coding: utf-8 -*-
"""运行时状态。

原来散落在模块顶部的全局变量，全部收进 AppState 一个对象里，
由 app.run() 创建后逐层传参（每个函数第一个参数都是 st）。
好处是：谁改了状态一目了然，也方便在 PC 上做单元测试。
"""

import ball.config as cfg


class AppState(object):

    def __init__(self, img_w, img_h):
        self.img_w = img_w
        self.img_h = img_h

        # ---------- 当前期望点 / 锁定点 ----------
        self.lock_cx = img_w / 2.0
        self.lock_cy = img_h / 2.0
        self.lock_cr = 30.0

        # ---------- 期望点列表 ----------
        self.target_list = []
        self.target_idx = 0
        self.editing_idx = -1

        # ---------- 界面状态 ----------
        self.in_setting = False
        self.in_scheme = False
        self.in_calib = False
        self.calib_step = 0          # 0=左端点 1=角度 2=长度&m/p
        self.edit_x = img_w / 2.0
        self.edit_y = img_h / 2.0

        # ---------- 调平线参数 ----------
        # 左端点默认放在画面 1/4 处（与原程序主函数一致）
        self.line_x0 = img_w * 0.25
        self.line_y0 = img_h / 2.0
        self.line_len_pix = cfg.LINE_LEN_PIX
        self.line_theta = cfg.LINE_THETA
        self.m_per_pix = cfg.M_PER_PIX

        # ---------- 方案 ----------
        self.scheme_cache = []
        self.scheme_page = 0
        self.default_scheme_name = ""   # 文件里 #default= 记录的开机方案

        # ---------- 工作模式 ----------
        self.work_mode = cfg.DEFAULT_MODE
        self.need_recapture = False     # 模式2：是否在等待重新捕获期望点
        self.last_detect_ms = 0         # 最近一次真正识别到小球的时间

        # ---------- 提示条 ----------
        self.toast_msg = ""
        self.toast_until = 0

        # ---------- 帧率统计 ----------
        self.fps = 0
        self.fps_count = 0
        self.fps_last = 0

    # 是否模式2
    def is_auto(self):
        return self.work_mode == cfg.MODE_AUTO

    # 期望点是否需要重捕（只有模式2会为 True）
    def waiting_recapture(self):
        return self.is_auto() and self.need_recapture