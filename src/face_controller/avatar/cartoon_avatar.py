"""Cartoon avatar renderer — refactored from avatar_renderer.py.

All drawing logic is preserved exactly; public API is unchanged.
"""

from __future__ import annotations

import math

import cv2 as cv
import numpy as np

from face_controller.utils.geometry import distance


class CartoonAvatar:
    """Renders an animated 2-D cartoon face onto a numpy canvas.

    Parameters are normalised so they are scale-independent:

    * ``eyebrow_raise`` : 0–1  (0 = neutral, 1 = fully raised)
    * ``blink_left``    : 0–1  (0 = open, 1 = closed)
    * ``blink_right``   : 0–1
    * ``head_turn``     : -1–1 (negative = left, positive = right)
    * ``mouth_open``    : 0–1  (0 = closed smile, 1 = wide open)
    """

    def __init__(self, canvas_size: tuple[int, int] = (400, 400)) -> None:
        self.canvas_size   = canvas_size
        self.canvas_center = (canvas_size[0] // 2, canvas_size[1] // 2)

        # Avatar proportions
        self.head_size      = 120
        self.eye_size       = 25
        self.eyebrow_length = 40
        self.mouth_width    = 60

        # Animation smoothing state
        self.smooth_factor      = 0.3
        self.prev_eyebrow_raise = 0.0
        self.prev_blink_left    = 0.0
        self.prev_blink_right   = 0.0
        self.prev_head_turn     = 0.0
        self.prev_mouth_open    = 0.0

        # Colours (BGR)
        self.skin_color    = (255, 220, 177)
        self.eye_color     = (255, 255, 255)
        self.pupil_color   = (50, 50, 50)
        self.eyebrow_color = (101, 67, 33)
        self.mouth_color   = (200, 100, 100)
        self.outline_color = (0, 0, 0)

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------

    def _smooth(self, current: float, previous: float, factor: float | None = None) -> float:
        f = factor if factor is not None else self.smooth_factor
        return previous + (current - previous) * f

    def _draw_head(self, canvas: np.ndarray, head_turn: float) -> tuple[int, int]:
        cx = self.canvas_center[0] + int(head_turn * 30)
        cy = self.canvas_center[1]
        # Shadow
        cv.ellipse(canvas, (cx + 5, cy + 5),
                   (self.head_size + 10, self.head_size + 20),
                   0, 0, 360, (200, 200, 200), -1)
        # Head fill
        cv.ellipse(canvas, (cx, cy),
                   (self.head_size, self.head_size + 20),
                   0, 0, 360, self.skin_color, -1)
        # Outline
        cv.ellipse(canvas, (cx, cy),
                   (self.head_size, self.head_size + 20),
                   0, 0, 360, self.outline_color, 3)
        return cx, cy

    def _draw_eyes(self, canvas: np.ndarray, cx: int, cy: int,
                   blink_left: float, blink_right: float, head_turn: float) -> None:
        ey            = cy - 30
        lx            = cx - 35 + int(head_turn * 10)
        rx            = cx + 35 + int(head_turn * 10)
        lh            = max(5, self.eye_size - int(blink_left  * 20))
        rh            = max(5, self.eye_size - int(blink_right * 20))

        for ex, eh in ((lx, lh), (rx, rh)):
            cv.ellipse(canvas, (ex, ey), (self.eye_size, eh),
                       0, 0, 360, self.eye_color, -1)
            cv.ellipse(canvas, (ex, ey), (self.eye_size, eh),
                       0, 0, 360, self.outline_color, 2)
            if eh > 10:
                px = ex + int(head_turn * 5)
                cv.circle(canvas, (px, ey), int(eh * 0.6), self.pupil_color, -1)
                cv.circle(canvas, (px - 3, ey - 3), 3, (255, 255, 255), -1)

    def _draw_eyebrows(self, canvas: np.ndarray, cx: int, cy: int,
                       eyebrow_raise: float, head_turn: float) -> None:
        by  = cy - 60 - int(eyebrow_raise * 15)
        lbx = cx - 35 + int(head_turn * 10)
        rbx = cx + 35 + int(head_turn * 10)
        t   = max(3, 8 - int(eyebrow_raise * 3))
        hl  = self.eyebrow_length // 2
        raise_slant = int(eyebrow_raise * 5)
        cv.line(canvas, (lbx - hl, by), (lbx + hl, by - raise_slant), self.eyebrow_color, t)
        cv.line(canvas, (rbx - hl, by - raise_slant), (rbx + hl, by), self.eyebrow_color, t)

    def _draw_nose(self, canvas: np.ndarray, cx: int, cy: int, head_turn: float) -> None:
        nx = cx + int(head_turn * 15)
        ny = cy + 5
        pts = np.array([[nx, ny - 10], [nx - 8, ny + 5], [nx + 8, ny + 5]], np.int32)
        cv.fillPoly(canvas, [pts], self.skin_color)
        cv.polylines(canvas, [pts], True, self.outline_color, 2)
        cv.circle(canvas, (nx - 4, ny + 2), 2, self.outline_color, -1)
        cv.circle(canvas, (nx + 4, ny + 2), 2, self.outline_color, -1)

    def _draw_mouth(self, canvas: np.ndarray, cx: int, cy: int,
                    mouth_open: float, head_turn: float) -> None:
        mx = cx + int(head_turn * 12)
        my = cy + 50
        mh = max(5, 15 + int(mouth_open * 20))
        hw = self.mouth_width // 2
        if mouth_open > 0.3:
            cv.ellipse(canvas, (mx, my), (hw, mh), 0, 0, 360, (50, 50, 50), -1)
            cv.ellipse(canvas, (mx, my), (hw, mh), 0, 0, 360, self.outline_color, 2)
            if mh > 20:
                ty = my - mh // 3
                for i in range(-2, 3):
                    tx = mx + i * 8
                    cv.rectangle(canvas, (tx - 2, ty - 5), (tx + 2, ty + 5),
                                 (255, 255, 255), -1)
        else:
            pts = np.array([
                [mx - hw,      my],
                [mx - hw // 2, my + 8],
                [mx,           my + 10],
                [mx + hw // 2, my + 8],
                [mx + hw,      my],
            ], np.int32)
            cv.fillPoly(canvas, [pts], self.mouth_color)
            cv.polylines(canvas, [pts], False, self.outline_color, 3)

    def _draw_hair(self, canvas: np.ndarray, cx: int, cy: int, head_turn: float) -> None:
        hair_color = (101, 67, 33)
        pts = []
        for i in range(-60, 61, 20):
            x = cx + i + int(head_turn * 20)
            y = cy - self.head_size - 10 + abs(i) // 8
            pts.append([x, y])
        if len(pts) > 2:
            cv.polylines(canvas, [np.array(pts, np.int32)], False, hair_color, 8)

    @staticmethod
    def _add_effects(canvas: np.ndarray) -> None:
        for pos in ((50, 50), (350, 80), (80, 350), (320, 320)):
            cv.line(canvas, (pos[0] - 5, pos[1]), (pos[0] + 5, pos[1]), (255, 255, 0), 2)
            cv.line(canvas, (pos[0], pos[1] - 5), (pos[0], pos[1] + 5), (255, 255, 0), 2)
            cv.circle(canvas, pos, 3, (255, 255, 255), -1)

    # ------------------------------------------------------------------
    # Public render method
    # ------------------------------------------------------------------

    def render_avatar(
        self,
        eyebrow_raise: float,
        blink_left: float,
        blink_right: float,
        head_turn: float,
        mouth_open: float = 0.0,
    ) -> np.ndarray:
        """Render the complete avatar for the current expression state.

        Args:
            eyebrow_raise: 0–1
            blink_left:    0–1
            blink_right:   0–1
            head_turn:     -1 to +1
            mouth_open:    0–1

        Returns:
            BGR numpy array of shape (canvas_height, canvas_width, 3).
        """
        # Smooth all parameters
        self.prev_eyebrow_raise = self._smooth(eyebrow_raise, self.prev_eyebrow_raise)
        self.prev_blink_left    = self._smooth(blink_left,    self.prev_blink_left)
        self.prev_blink_right   = self._smooth(blink_right,   self.prev_blink_right)
        self.prev_head_turn     = self._smooth(head_turn,     self.prev_head_turn, 0.2)
        self.prev_mouth_open    = self._smooth(mouth_open,    self.prev_mouth_open)

        canvas = np.full(
            (self.canvas_size[1], self.canvas_size[0], 3),
            255, dtype=np.uint8
        )

        ht = self.prev_head_turn
        cx, cy = self._draw_head(canvas, ht)
        self._draw_hair(canvas, cx, cy, ht)
        self._draw_eyebrows(canvas, cx, cy, self.prev_eyebrow_raise, ht)
        self._draw_eyes(canvas, cx, cy,
                        self.prev_blink_left, self.prev_blink_right, ht)
        self._draw_nose(canvas, cx, cy, ht)
        self._draw_mouth(canvas, cx, cy, self.prev_mouth_open, ht)
        self._add_effects(canvas)

        cv.rectangle(canvas, (0, 0),
                     (self.canvas_size[0] - 1, self.canvas_size[1] - 1),
                     (100, 100, 100), 2)
        return canvas
