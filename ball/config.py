# -*- coding: utf-8 -*-
"""全局参数配置。

所有"可以手改"的常量集中在这里，改参数只改这一个文件。
注意：MicroPython 不支持 f-string，本工程统一用 % 格式化。
"""

# ===================== 模型与显示 =====================
KMODEL_PATH = "/sdcard/steel_ball.kmodel"
LABELS = ["steel_ball"]
MODEL_INPUT_SIZE = [320, 320]

DISPLAY_MODE = "auto"
DISPLAY_SIZE = [800, 480]
RGB888P_SIZE = [800, 480]

CONF_THRESHOLD = 0.5
NMS_THRESHOLD = 0.45
MAX_BOXES = 50

# ===================== 期望点切换 =====================
# True: 走完最后一个回到第一个；False: 到达最后一个后保持不变
LOOP_MODE = False
# 左/右半边长按判定时长(ms)
SIDE_HOLD_MS = 800
# 到达判定距离(像素)
HIT_THRESHOLD = 15.0

# ===================== 设置界面按键 =====================
STEP_SINGLE = 1.0          # 单击步进
HOLD_DELAY = 300           # 长按起效延时(ms)
HOLD_INTERVAL = 35         # 长按重复间隔(ms)
HOLD_STEP1 = 2.0           # <900ms 的步长
HOLD_STEP2 = 5.0           # <1800ms 的步长
HOLD_STEP3 = 10.0          # 更长按的步长
RELEASE_DEBOUNCE = 3       # 松手消抖帧数

# 调平线界面长按档位：(按住时长上限 ms, 步长)
CALIB_HOLD_STEPS = ((900, 2), (1800, 5), (600000, 10))

# ===================== 方案文件 =====================
SCHEME_FILE = "/sdcard/schemes.txt"
SCHEME_ROWS_PER_PAGE = 6

# ===================== 调平线默认值 =====================
LINE_X0 = 200.0            # 左端点 x(像素)
LINE_Y0 = 240.0            # 左端点 y(像素)
LINE_LEN_PIX = 300.0       # 线段长度(像素)
LINE_THETA = 0.0           # 角度(弧度)，0 表示水平向右
M_PER_PIX = 250.0 / 627.0  # 每像素对应毫米数

LEN_STEP = 5.0             # 长度每次 ±5 像素
MP_STEP = 0.001            # m/p 每次 ±0.001
LEN_MIN = 20.0
LEN_MAX = 2000.0
MP_MIN = 0.0001
MP_MAX = 100.0

# ===================== 工作模式 =====================
MODE_FIXED = 1   # 模式1：预设多点期望坐标（原逻辑）
MODE_AUTO = 2    # 模式2：丢球超时自动重置期望点，忽略预设期望坐标
MODE_NAMES = {
    MODE_FIXED: "模式1：预设点",
    MODE_AUTO: "模式2：丢球3s重置",
}
MODE_SHORT = {
    MODE_FIXED: "预设点",
    MODE_AUTO: "自动重捕",
}
DEFAULT_MODE = MODE_FIXED
# 模式2：连续多久未识别到小球就重置期望点(ms)
LOST_RESET_MS = 3000

# ===================== 串口 =====================
UART_TX_PIN = 11
UART_RX_PIN = 12
UART_BAUDRATE = 115200