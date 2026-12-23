# -*- coding: utf-8 -*-
"""钢球视觉控制程序（模块化版本）。

部署到 K230（庐山派 CanMV）后目录结构应为：

    /sdcard/main.py          <- 本文件
    /sdcard/ball/            <- 整个 ball 包
        __init__.py
        config.py            参数配置
        state.py             运行时状态
        geometry.py          调平线几何
        gateway.py           串口 + 提示条
        control.py           模式管理 + 误差计算
        storage.py           方案文件读写
        actions.py           界面操作（状态迁移）
        vision.py            YOLO11 封装
        touch.py             触摸状态机
        ui_layout.py         按钮布局与命中
        ui_theme.py          绘制基础件
        ui_screens.py        各界面绘制
        app.py               装配与主循环
    /sdcard/steel_ball.kmodel
    /sdcard/schemes.txt      （首次运行自动生成）
"""

import sys

# CanMV 默认把 /sdcard 放在 sys.path 里，这里再兜一次，防止从别的目录启动时找不到 ball 包
if "/sdcard" not in sys.path:
    sys.path.append("/sdcard")

from ball.app import run

run()