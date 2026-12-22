# K230 钢球视觉控制

---

## 一、部署到开发板

板子上只需要两样东西：`main.py` 和 `ball/` 目录，模型与方案文件放在 `/sdcard` 根目录。

```
/sdcard/
├── main.py                # 入口，从 ball_app/main.py 拷过去
├── ball/                  # 整个包目录拷过去（ball_app/ball/ 下的 .py 全部）
│   ├── __init__.py
│   ├── config.py
│   ├── state.py
│   ├── geometry.py
│   ├── gateway.py
│   ├── control.py
│   ├── storage.py
│   ├── actions.py
│   ├── vision.py
│   ├── touch.py
│   ├── ui_layout.py
│   ├── ui_theme.py
│   ├── ui_screens.py
│   └── app.py
├── steel_ball.kmodel      # 与原来同一个模型文件
└── schemes.txt            # 首次运行自动生成，不用手动建
```

拷贝步骤（CanMV IDE / 读卡器均可）：

1. 把 `ball_app/ball/` 整个目录拷到 `/sdcard/ball/`。
2. 把 `ball_app/main.py` 拷到 `/sdcard/main.py`（覆盖旧的单文件程序）。
3. `steel_ball.kmodel` 保持在 `/sdcard/steel_ball.kmodel` 不变。
4. 重新上电或 IDE 里运行 `main.py`。

---

## 二、目录分层

| 文件 | 职责 |
| --- | --- |
| `main.py` | 唯一入口，`from ball.app import run; run()` |
| `ball/config.py` | 所有可调参数：模型路径、期望点切换阈值、按键长按分档、调平线默认值与钳位范围、方案文件名、串口引脚与参数、模式常量 |
| `ball/state.py` | `AppState`：把原来的几十个全局变量收拢成一个对象（界面标志、期望点列表、调平线、模式、锁定点、丢球计时…） |
| `ball/geometry.py` | 纯函数几何计算：调平线右端点、毫米长度、投影、px→mm、距离、长度/m/p 夹紧 |
| `ball/gateway.py` | 外部 I/O：打开 UART2、发 `X,%.2f;`、弹提示条 |
| `ball/control.py` | 误差计算核心：`compute_error()` 按模式分派到 `_compute_fixed`（模式1，原逻辑）/ `_compute_auto`（模式2）；`set_work_mode()` / `toggle_mode()` |
| `ball/storage.py` | 方案文件：建文件、读、写、保存当前、套用第 n 个、开机加载默认方案 |
| `ball/actions.py` | 界面里的动作：期望点增删改、退出设置、进调平线三步、调平线按钮与打点、方案菜单、设置界面按钮分派 |
| `ball/vision.py` | `Detector`：YOLO11 初始化、推理、绘制、`_filter` 锁存（`last_res` + `detect_ok`） |
| `ball/touch.py` | `TouchFSM`：按下瞬间解析按钮、松手消抖、长按计时、长度/m/p 分档步长 |
| `ball/ui_layout.py` | `Layout`：三套界面的按钮矩形、命中测试、方案列表行矩形、屏幕左右半区 |
| `ball/ui_theme.py` | 绘制原语：文字宽度、按钮、居中文字、线段安全裁剪、调平线、提示条、调平线长度/角度显示 |
| `ball/ui_screens.py` | 整屏绘制：设置界面、调平线界面、方案列表、识别界面 HUD（含模式状态） |
| `ball/app.py` | `run()` 做硬件初始化并循环；`step()` 处理单帧（触摸 → 界面分派 → 识别 → 误差 → 绘制 → 长按动作） |

数据流一句话：`step()` 拿一帧 → `Detector.run()` 出框并锁存 → `control.compute_error()` 算沿调平线的毫米误差 → `gateway.send_error()` 串口发出 → `ui_screens.draw_hud()` 显示。

---

## 三、两个工作模式

识别界面左上角信息栏最后两行会显示当前模式；设置界面里有一整行「模式」按钮，点一下切换，切完即写入当前方案。

**模式1（预设期望点，默认）**
和原程序完全一致：按 `target_list` 里的预设点走，球沿调平线方向的投影进入 `HIT_THRESHOLD` 就切下一个点；右半边长按进设置界面；丢球不做任何重置。左半边长按会把球当前位置锁定为期望点，这一点**只在没有预设点时生效**（有预设点时期望点由列表决定，与原程序行为一致）。

**模式2（丢球自动重捕）**
- 自动忽略预设期望点，`target_list` 不参与误差计算（设置里仍可编辑保存，只是模式2 下不生效）。
- 连续 **3 秒**（`LOST_RESET_MS = 3000`）没识别到球 → 进入「等待重新捕获」，这期间串口发 `X,0.00;`，屏幕提示「模式2：等待重新捕获期望点」。
- 重置后**第一次**识别到球的位置即为新的期望点，该帧误差为 0，之后正常输出。
- 左半边长按锁定被忽略并给出提示；进出设置界面不会覆盖自动期望点。
- 是否"识别到"用的是锁存标志 `detect_ok`（本帧是否真的检出），不是上一帧残留的框，避免丢球时被旧框糊住永不重置。

---

## 四、方案文件 `schemes.txt`

首次运行自动生成，UTF-8，格式：

```
#default=方案名
# 格式：方案名|x1,y1;x2,y2|x0,y0,len_pix,theta_rad,m_per_pix|mode
默认|400.00,240.00|40.00,20.00,350.000,0.000000,0.398725|1
右边压线|600.00,240.00|100.00,200.00,400.000,0.100000,0.400000|2
```

- 第 1 段：方案名（自己起，重名会覆盖同名的旧方案）。
- 第 2 段：预设期望点列表，逗号分 x/y，分号分点，可以留空（`||`），模式2 的方案允许没有点。
- 第 3 段：调平线左端点 `x0,y0`、像素长度、弧度角、每像素毫米数。
- 第 4 段：模式号，`1` 或 `2`；**老文件没有这一段时按 1 处理**，所以旧 `schemes.txt` 直接能用。
- 首行 `#default=` 记录开机加载哪个方案；在方案列表里选中某个方案后会自动更新这一行。

开机流程：`storage.boot_load_default()` → 读 `#default` → 找到就恢复期望点 + 调平线 + 模式；名字找不到或文件为空就取第一个方案；文件不存在就生成一份带屏幕中心点、当前调平线参数、模式1 的「默认」方案。

---

## 五、改参数去哪

几乎全部在 `ball/config.py`：

| 想改什么 | 变量 |
| --- | --- |
| 模型文件路径 | `KMODEL_PATH` |
| 到点判定阈值 | `HIT_THRESHOLD` |
| 丢球多久重置期望点 | `LOST_RESET_MS` |
| 长按进入设置的时间 | `SIDE_HOLD_MS` |
| 长按步进分档 | `CALIB_HOLD_STEPS`、`HOLD_STEP1/2/3` |
| 调平线默认左端点/长度/角度/m per pix | `LINE_*`、`M_PER_PIX` |
| 调平线可调范围 | `LEN_MIN/MAX`、`MP_MIN/MAX`、长度与 m/p 步长 |
| 方案文件名 | `SCHEME_FILE`（默认 `/sdcard/schemes.txt`） |
| 串口引脚/波特率/校验 | `UART_*` |
| 方案列表每页行数 | `SCHEME_ROWS_PER_PAGE` |

---
##

---

## 六、上板自检清单

1. 开机后屏幕正常出图、右上角有 FPS，识别框跟着钢球走。
2. 设置界面「模式」按钮点击后立即变成「模式2 丢球3s重置」，退出设置后 HUD 显示 `mode:2 自动重捕`。
3. 模式2 下把球拿走 3 秒，HUD 出现「等待重新捕获期望点」，串口助手能看到 `X,0.00;`；放回去那一帧误差为 0。
4. 在方案列表里选中一个模式2 的方案，断电重启，开机模式仍是模式2（说明 `#default` 生效）。
5. 调平线的「设置调平线」三步（左端点 → 角度 → 长度/m per pix）与原程序操作一致，长度长按分档仍是 2/5/10。

任何一步不对，先看串口是否正常打开（`UART2 TX=GPIO11 RX=GPIO12 115200 ODD`），再跑一遍 PC 测试确认逻辑层没问题。


作者: 困死我了