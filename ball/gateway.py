# -*- coding: utf-8 -*-
"""串口与提示条这类"最底层"的公共能力。"""

import time

import ball.config as cfg
import ball.state as state_mod


# ===================== 串口 =====================

def open_uart():
    """初始化 UART2（TX/RX 引脚按 config 配置），返回 UART 对象。"""
    from machine import UART, FPIOA

    fpioa = FPIOA()
    fpioa.set_function(cfg.UART_TX_PIN, FPIOA.UART2_TXD)
    fpioa.set_function(cfg.UART_RX_PIN, FPIOA.UART2_RXD)
    return UART(UART.UART2,
                bits=UART.EIGHTBITS,
                baudrate=cfg.UART_BAUDRATE,
                parity=UART.PARITY_ODD,
                stop=UART.STOPBITS_ONE)


def send_error(uart, dx_mm):
    """发送一帧误差： X,<毫米>;\\n"""
    buf = "X,%.2f;\n" % dx_mm
    uart.write(buf.encode("utf-8"))


# ===================== 提示条 =====================

def toast(st, msg, ms=2000):
    st.toast_msg = msg
    st.toast_until = time.ticks_ms() + ms
    print("[提示]", msg)