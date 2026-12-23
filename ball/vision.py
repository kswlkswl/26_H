# -*- coding: utf-8 -*-
"""YOLO11 封装 + 单目标锁存过滤。

filter 的语义（与原程序一致）：
- 本帧有框 -> 取置信度最高的那个，锁存下来；
- 本帧没框 -> detect_ok=False，返回上一次锁存的结果（画面上的框不会闪）。
所以"本帧是否真的看到球"要看 detect_ok，不能只看返回结果是否为空。
"""

import ball.config as cfg


class Detector(object):

    def __init__(self, display_size):
        from libs.YOLO import YOLO11

        self.yolo = YOLO11(
            task_type="detect",
            mode="video",
            kmodel_path=cfg.KMODEL_PATH,
            labels=cfg.LABELS,
            rgb888p_size=cfg.RGB888P_SIZE,
            display_size=display_size,
            conf_thresh=cfg.CONF_THRESHOLD,
            nms_thresh=cfg.NMS_THRESHOLD,
            max_boxes_num=cfg.MAX_BOXES,
            debug_mode=0
        )
        self.last_res = None
        self.detect_ok = False

    def setup(self):
        self.yolo.config_preprocess()

    def run(self, frame):
        """跑一帧推理，返回过滤后的单目标结果。"""
        return self._filter(self.yolo.run(frame))

    def draw(self, res, img):
        self.yolo.draw_result(res, img)

    def deinit(self):
        self.yolo.deinit()

    def _filter(self, res):
        boxes = None
        classes = None
        confs = None
        if res is not None and len(res) >= 3:
            boxes = res[0]
            classes = res[1]
            confs = res[2]

        # 本帧没数据 / 没框 -> 返回最后一次检测到的结果
        if boxes is None or len(boxes) == 0:
            self.detect_ok = False
            if self.last_res is not None:
                return self.last_res
            return [[], [], []]

        # 不做任何类别过滤，直接取置信度最高的那个
        best_i = 0
        best_conf = confs[0]
        for i in range(1, len(boxes)):
            if confs[i] > best_conf:
                best_conf = confs[i]
                best_i = i
        self.last_res = [[boxes[best_i]], [classes[best_i]], [best_conf]]
        self.detect_ok = True
        return self.last_res