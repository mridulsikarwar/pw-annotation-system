"""
High-Precision Audio-Synchronized Handwritten Video Renderer Module
Renders beautiful natural handwriting with character-level reveal and exact audio synchronization.
"""

import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d


class AnnotationRenderer:
    def __init__(self, background_path: str, fps: int = 30):
        self.fps = fps
        self.bg_bgr = cv2.imread(background_path)
        self.height, self.width = self.bg_bgr.shape[:2]

        # Load fonts with Linux / Cloud / macOS compatibility
        font_candidates = [
            "/System/Library/Fonts/Noteworthy.ttc",
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/fonts/Caveat.ttf"),
        ]
        font_path = None
        for fc in font_candidates:
            if os.path.exists(fc):
                font_path = fc
                break

        if font_path:
            self.font_main = ImageFont.truetype(font_path, 36)
            self.font_sub = ImageFont.truetype(font_path, 22)
            self.font_note = ImageFont.truetype(font_path, 26)
            self.font_sub_label = ImageFont.truetype(font_path, 24)
        else:
            self.font_main = ImageFont.load_default()
            self.font_sub = self.font_main
            self.font_note = self.font_main
            self.font_sub_label = self.font_main

        self.stroke_cache = {}
        self.text_cache = {}

    def get_font_for_style(self, style: str):
        if style in ["sub", "sup"]:
            return self.font_sub
        elif style == "note":
            return self.font_note
        elif style == "sub_label":
            return self.font_sub_label
        return self.font_main

    def prepare_assets(self, plan: list):
        """
        Pre-computes vector shapes and spline geometry.
        """
        print("[Renderer] Pre-computing spline curves and exact layout coordinates...")
        np.random.seed(42)

        for item in plan:
            i_type = item["type"]
            i_id = item["id"]

            if i_type == "spline_stroke":
                kind = item["kind"]
                if kind == "underline":
                    x1, y1, x2, y2 = item["coords"]
                    n = 45
                    xs = np.linspace(x1, x2, n)
                    ys = np.linspace(y1, y2, n) + 1.2 * np.sin(np.linspace(0, np.pi, n)) + np.random.normal(0, 0.3, n)
                    pts = np.column_stack((xs, ys))
                    self.stroke_cache[i_id] = np.column_stack((gaussian_filter1d(pts[:, 0], 1.2), gaussian_filter1d(pts[:, 1], 1.2)))

                elif kind == "box":
                    x, y, w, h = item["bbox"]
                    p1 = np.column_stack((np.linspace(x, x + w, 30), np.full(30, y)))
                    p2 = np.column_stack((np.full(20, x + w), np.linspace(y, y + h, 20)))
                    p3 = np.column_stack((np.linspace(x + w, x, 30), np.full(30, y + h)))
                    p4 = np.column_stack((np.full(20, x), np.linspace(y + h, y, 20)))
                    raw = np.vstack([p1, p2, p3, p4]) + np.random.normal(0, 0.7, (100, 2))
                    self.stroke_cache[i_id] = np.column_stack((gaussian_filter1d(raw[:, 0], 1.5), gaussian_filter1d(raw[:, 1], 1.5)))

                elif kind == "circle":
                    cx, cy = item["center"]
                    rx, ry = item["radii"]
                    n = 110
                    theta = np.linspace(0, 2 * np.pi * 1.15, n)
                    noise_r = np.random.normal(0, 0.8, n)
                    xs = cx + (rx + noise_r) * np.cos(theta)
                    ys = cy + (ry + noise_r) * np.sin(theta)
                    self.stroke_cache[i_id] = np.column_stack((gaussian_filter1d(xs, 1.5), gaussian_filter1d(ys, 1.5)))

                elif kind == "checkmark":
                    pts = np.array(item["points"], dtype=float)
                    p1 = np.column_stack((np.linspace(pts[0, 0], pts[1, 0], 18), np.linspace(pts[0, 1], pts[1, 1], 18)))
                    p2 = np.column_stack((np.linspace(pts[1, 0], pts[2, 0], 28), np.linspace(pts[1, 1], pts[2, 1], 28)))
                    raw = np.vstack([p1, p2]) + np.random.normal(0, 0.4, (46, 2))
                    self.stroke_cache[i_id] = np.column_stack((gaussian_filter1d(raw[:, 0], 1.2), gaussian_filter1d(raw[:, 1], 1.2)))

            elif i_type == "rad_hook":
                x, y = item["position"]
                hook = [
                    (x, y + 22),
                    (x + 6, y + 26),
                    (x + 13, y + 46),
                    (x + 23, y - 4)
                ]
                # Spline for hook
                t = np.linspace(0, 1, 35)
                hx = np.interp(t, np.linspace(0, 1, len(hook)), [p[0] for p in hook])
                hy = np.interp(t, np.linspace(0, 1, len(hook)), [p[1] for p in hook])
                self.stroke_cache[i_id] = np.column_stack((gaussian_filter1d(hx, 1.0), gaussian_filter1d(hy, 1.0)))

            elif i_type == "rad_bar":
                x1 = item["x_start"]
                x2 = item["x_end"]
                y = item["y"]
                n = 40
                xs = np.linspace(x1, x2, n)
                ys = np.full(n, y) + np.random.normal(0, 0.3, n)
                self.stroke_cache[i_id] = np.column_stack((xs, gaussian_filter1d(ys, 1.0)))

    def draw_tapered_stroke(self, frame: np.ndarray, pts: np.ndarray, color=(25, 25, 25), base_thickness=3.2):
        n = len(pts)
        if n < 2:
            return
        for i in range(n - 1):
            p1 = tuple(pts[i].astype(int))
            p2 = tuple(pts[i + 1].astype(int))
            dx = pts[i + 1, 0] - pts[i, 0]
            dy = pts[i + 1, 1] - pts[i, 1]
            angle = np.arctan2(dy, dx)
            thick = max(1, int(round(base_thickness * (0.8 + 0.4 * abs(np.sin(angle))))))
            cv2.line(frame, p1, p2, color, thick, cv2.LINE_AA)

    def draw_pen_stylus(self, frame: np.ndarray, x: int, y: int, color=(40, 40, 230)):
        cv2.circle(frame, (x, y), 9, (255, 180, 180), 1, cv2.LINE_AA)
        cv2.circle(frame, (x, y), 6, (255, 120, 120), 2, cv2.LINE_AA)
        cv2.circle(frame, (x, y), 3, color, -1, cv2.LINE_AA)

    def render_frame(self, t: float, plan: list) -> np.ndarray:
        frame = self.bg_bgr.copy()
        active_stylus = None
        text_overlays = []

        for item in plan:
            start_t = item["start_time"]
            end_t = item["end_time"]

            if t < start_t:
                continue

            p = min(1.0, (t - start_t) / max(0.01, end_t - start_t))
            i_type = item["type"]
            i_id = item["id"]
            col = tuple(item.get("color", [25, 25, 25]))
            bgr_col = (col[2], col[1], col[0]) if len(col) == 3 else col
            thick = float(item.get("thickness", 3.2))

            # 1. Text Token (characters progressively revealed)
            if i_type == "text_token":
                text = item["text"]
                font = self.get_font_for_style(item.get("style", "main"))
                x, y = item["position"]

                # Character-level progressive reveal
                num_chars = len(text)
                chars_to_draw = max(1, int(round(p * num_chars)))
                sub_text = text[:chars_to_draw]

                text_overlays.append((sub_text, (x, y), font, col))

                if p < 1.0:
                    # Place stylus tip at the active writing boundary
                    dummy = Image.new('RGB', (10, 10))
                    d = ImageDraw.Draw(dummy)
                    w_curr = int(d.textlength(sub_text, font=font))
                    active_stylus = (x + w_curr + 2, y + 20, (30, 30, 210))

            # 2. Vector Shapes & Radical Strokes
            elif i_type in ["spline_stroke", "rad_hook", "rad_bar"]:
                if i_id in self.stroke_cache:
                    pts = self.stroke_cache[i_id]
                    n = len(pts)
                    if n > 1:
                        curr_n = max(2, int(p * n))
                        partial_pts = pts[:curr_n]
                        self.draw_tapered_stroke(frame, partial_pts, bgr_col, thick)

                        if p < 1.0:
                            lead = partial_pts[-1]
                            active_stylus = (int(lead[0]), int(lead[1]), bgr_col)

        # Composite handwritten text with PIL
        if text_overlays:
            pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            draw = ImageDraw.Draw(pil_img)
            for txt, pos, font, color in text_overlays:
                draw.text(pos, txt, font=font, fill=tuple(color))
            frame = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

        # Render active stylus pen tip
        if active_stylus is not None:
            self.draw_pen_stylus(frame, active_stylus[0], active_stylus[1], active_stylus[2])

        return frame
