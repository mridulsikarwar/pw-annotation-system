"""
True Vector Handwritten Mathematical Stroke Library
Generates authentic parametric human handwriting strokes for educational problem solving.
"""

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import interp1d


def smooth_path(pts: np.ndarray, sigma: float = 1.0) -> np.ndarray:
    if len(pts) < 4:
        return pts
    xs = gaussian_filter1d(pts[:, 0], sigma=sigma)
    ys = gaussian_filter1d(pts[:, 1], sigma=sigma)
    return np.column_stack((xs, ys))


def get_cubic_spline(control_pts: np.ndarray, num_points: int = 25) -> np.ndarray:
    n = len(control_pts)
    t_in = np.linspace(0, 1, n)
    t_out = np.linspace(0, 1, num_points)
    fx = interp1d(t_in, control_pts[:, 0], kind='cubic')
    fy = interp1d(t_in, control_pts[:, 1], kind='cubic')
    return np.column_stack((fx(t_out), fy(t_out)))


def get_raw_glyph_strokes(ch: str) -> list:
    """
    Returns list of stroke paths in normalized [0, 1] x [0, 1] character box.
    """
    strokes = []

    if ch == 'd':
        t = np.linspace(0.2 * np.pi, 2.2 * np.pi, 25)
        oval = np.column_stack((0.45 + 0.35 * np.cos(t), 0.65 + 0.28 * np.sin(t)))
        stem = np.column_stack((np.full(20, 0.8), np.linspace(0.12, 0.95, 20)))
        tail = np.column_stack((np.linspace(0.8, 0.92, 8), np.linspace(0.95, 0.92, 8)))
        strokes = [oval, np.vstack([stem, tail])]

    elif ch == '=':
        bar1 = np.column_stack((np.linspace(0.15, 0.85, 15), np.linspace(0.42, 0.43, 15)))
        bar2 = np.column_stack((np.linspace(0.15, 0.85, 15), np.linspace(0.58, 0.59, 15)))
        strokes = [bar1, bar2]

    elif ch == '+':
        h = np.column_stack((np.linspace(0.15, 0.85, 15), np.full(15, 0.5)))
        v = np.column_stack((np.full(15, 0.5), np.linspace(0.2, 0.8, 15)))
        strokes = [h, v]

    elif ch == '-':
        h = np.column_stack((np.linspace(0.15, 0.85, 15), np.full(15, 0.5)))
        strokes = [h]

    elif ch == '(':
        c = np.column_stack(([0.65, 0.45, 0.3, 0.25, 0.3, 0.45, 0.65],
                             [0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9]))
        strokes = [get_cubic_spline(c, 24)]

    elif ch == ')':
        c = np.column_stack(([0.35, 0.55, 0.7, 0.75, 0.7, 0.55, 0.35],
                             [0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9]))
        strokes = [get_cubic_spline(c, 24)]

    elif ch == '[':
        top = np.column_stack((np.linspace(0.65, 0.35, 8), np.full(8, 0.15)))
        stem = np.column_stack((np.full(18, 0.35), np.linspace(0.15, 0.88, 18)))
        bot = np.column_stack((np.linspace(0.35, 0.65, 8), np.full(8, 0.88)))
        strokes = [np.vstack([top, stem, bot])]

    elif ch == ']':
        top = np.column_stack((np.linspace(0.35, 0.65, 8), np.full(8, 0.15)))
        stem = np.column_stack((np.full(18, 0.65), np.linspace(0.15, 0.88, 18)))
        bot = np.column_stack((np.linspace(0.65, 0.35, 8), np.full(8, 0.88)))
        strokes = [np.vstack([top, stem, bot])]

    elif ch == ':':
        d1 = np.column_stack((np.full(4, 0.5), np.linspace(0.38, 0.42, 4)))
        d2 = np.column_stack((np.full(4, 0.5), np.linspace(0.65, 0.69, 4)))
        strokes = [d1, d2]

    elif ch == ',':
        dot = np.column_stack((np.full(4, 0.5), np.linspace(0.72, 0.76, 4)))
        tail = np.column_stack((np.linspace(0.5, 0.4, 6), np.linspace(0.76, 0.9, 6)))
        strokes = [np.vstack([dot, tail])]

    elif ch == 'x':
        s1 = np.column_stack((np.linspace(0.2, 0.8, 15), np.linspace(0.32, 0.92, 15)))
        s2 = np.column_stack((np.linspace(0.8, 0.2, 15), np.linspace(0.32, 0.92, 15)))
        strokes = [s1, s2]

    elif ch == 'y':
        s1 = np.column_stack((np.linspace(0.2, 0.5, 12), np.linspace(0.32, 0.72, 12)))
        s2 = np.column_stack((np.linspace(0.8, 0.3, 20), np.linspace(0.32, 1.15, 20)))
        strokes = [s1, s2]

    elif ch == 'z':
        t_bar = np.column_stack((np.linspace(0.2, 0.8, 10), np.full(10, 0.32)))
        diag = np.column_stack((np.linspace(0.8, 0.2, 15), np.linspace(0.32, 0.92, 15)))
        b_bar = np.column_stack((np.linspace(0.2, 0.8, 10), np.full(10, 0.92)))
        strokes = [np.vstack([t_bar, diag, b_bar])]

    elif ch == '0':
        t = np.linspace(0, 2 * np.pi, 25)
        strokes = [np.column_stack((0.5 + 0.3 * np.cos(t), 0.55 + 0.38 * np.sin(t)))]

    elif ch == '1':
        up = np.column_stack((np.linspace(0.35, 0.55, 8), np.linspace(0.25, 0.15, 8)))
        down = np.column_stack((np.linspace(0.55, 0.55, 20), np.linspace(0.15, 0.95, 20)))
        strokes = [np.vstack([up, down])]

    elif ch == '2':
        t = np.linspace(np.pi, 0, 15)
        top = np.column_stack((0.5 + 0.3 * np.cos(t), 0.35 - 0.2 * np.sin(t)))
        diag = np.column_stack((np.linspace(0.8, 0.2, 15), np.linspace(0.35, 0.92, 15)))
        base = np.column_stack((np.linspace(0.2, 0.85, 12), np.linspace(0.92, 0.92, 12)))
        strokes = [np.vstack([top, diag, base])]

    elif ch == '3':
        t1 = np.linspace(-np.pi / 2, np.pi / 2, 15)
        top = np.column_stack((0.45 + 0.3 * np.cos(t1), 0.35 + 0.18 * np.sin(t1)))
        t2 = np.linspace(-np.pi / 2, 0.7 * np.pi, 18)
        bot = np.column_stack((0.45 + 0.35 * np.cos(t2), 0.72 + 0.22 * np.sin(t2)))
        strokes = [np.vstack([top, bot])]

    elif ch == '4':
        down = np.column_stack((np.linspace(0.7, 0.2, 15), np.linspace(0.15, 0.65, 15)))
        cross = np.column_stack((np.linspace(0.2, 0.85, 15), np.full(15, 0.65)))
        stem = np.column_stack((np.full(18, 0.65), np.linspace(0.15, 0.95, 18)))
        strokes = [np.vstack([down, cross]), stem]

    elif ch == '5':
        top = np.column_stack((np.linspace(0.75, 0.3, 10), np.full(10, 0.2)))
        down = np.column_stack((np.full(8, 0.3), np.linspace(0.2, 0.5, 8)))
        t = np.linspace(-0.6 * np.pi, 0.7 * np.pi, 18)
        belly = np.column_stack((0.5 + 0.32 * np.cos(t), 0.7 + 0.22 * np.sin(t)))
        strokes = [top, np.vstack([down, belly])]

    elif ch == '6':
        t1 = np.linspace(0.2, 1.0, 15)
        spine = np.column_stack((0.7 - 0.4 * t1 ** 0.8, 0.15 + 0.55 * t1))
        theta = np.linspace(np.pi, -np.pi, 20)
        circle = np.column_stack((0.5 + 0.25 * np.cos(theta), 0.7 + 0.22 * np.sin(theta)))
        strokes = [np.vstack([spine, circle])]

    elif ch == '9':
        theta = np.linspace(0, 2 * np.pi, 20)
        head = np.column_stack((0.5 + 0.25 * np.cos(theta), 0.38 + 0.2 * np.sin(theta)))
        tail = np.column_stack((np.linspace(0.75, 0.4, 18), np.linspace(0.38, 0.95, 18)))
        strokes = [head, tail]

    elif ch == 'u':
        stem1 = np.column_stack((np.full(10, 0.25), np.linspace(0.32, 0.72, 10)))
        cup = np.column_stack((np.linspace(0.25, 0.75, 12), 0.72 + 0.16 * np.sin(np.linspace(0, np.pi, 12))))
        stem2 = np.column_stack((np.full(12, 0.75), np.linspace(0.32, 0.92, 12)))
        strokes = [np.vstack([stem1, cup, stem2])]

    elif ch == 'n':
        stem = np.column_stack((np.full(12, 0.25), np.linspace(0.32, 0.92, 12)))
        arch = np.column_stack((np.linspace(0.25, 0.75, 12), 0.48 - 0.16 * np.sin(np.linspace(0, np.pi, 12))))
        down = np.column_stack((np.full(10, 0.75), np.linspace(0.48, 0.92, 10)))
        strokes = [stem, np.vstack([arch, down])]

    elif ch == 'i':
        stem = np.column_stack((np.full(12, 0.5), np.linspace(0.4, 0.92, 12)))
        dot = np.column_stack((np.full(3, 0.5), np.linspace(0.22, 0.24, 3)))
        strokes = [stem, dot]

    elif ch == 't':
        stem = np.column_stack((np.full(15, 0.45), np.linspace(0.2, 0.88, 15)))
        cross = np.column_stack((np.linspace(0.25, 0.75, 10), np.full(10, 0.4)))
        strokes = [stem, cross]

    elif ch == 's':
        c = np.column_stack(([0.75, 0.5, 0.28, 0.48, 0.72, 0.5, 0.25],
                             [0.32, 0.22, 0.32, 0.55, 0.72, 0.88, 0.82]))
        strokes = [get_cubic_spline(c, 24)]

    elif ch == 'D':
        stem = np.column_stack((np.full(18, 0.25), np.linspace(0.15, 0.92, 18)))
        t = np.linspace(-np.pi / 2, np.pi / 2, 25)
        belly = np.column_stack((0.25 + 0.55 * np.cos(t), 0.53 + 0.39 * np.sin(t)))
        strokes = [stem, belly]

    elif ch == 'F':
        stem = np.column_stack((np.full(18, 0.25), np.linspace(0.15, 0.92, 18)))
        t_bar = np.column_stack((np.linspace(0.25, 0.8, 12), np.full(12, 0.15)))
        m_bar = np.column_stack((np.linspace(0.25, 0.65, 10), np.full(10, 0.48)))
        strokes = [stem, t_bar, m_bar]

    elif ch == 'o':
        t = np.linspace(0, 2 * np.pi, 25)
        strokes = [np.column_stack((0.5 + 0.3 * np.cos(t), 0.62 + 0.28 * np.sin(t)))]

    elif ch == 'r':
        stem = np.column_stack((np.full(12, 0.28), np.linspace(0.32, 0.92, 12)))
        arch = np.column_stack((np.linspace(0.28, 0.75, 10), 0.45 - 0.12 * np.sin(np.linspace(0, np.pi / 2, 10))))
        strokes = [stem, arch]

    elif ch == 'm':
        s1 = np.column_stack((np.full(10, 0.2), np.linspace(0.32, 0.92, 10)))
        a1 = np.column_stack((np.linspace(0.2, 0.55, 10), 0.48 - 0.16 * np.sin(np.linspace(0, np.pi, 10))))
        d1 = np.column_stack((np.full(8, 0.55), np.linspace(0.48, 0.92, 8)))
        a2 = np.column_stack((np.linspace(0.55, 0.85, 10), 0.48 - 0.16 * np.sin(np.linspace(0, np.pi, 10))))
        d2 = np.column_stack((np.full(8, 0.85), np.linspace(0.48, 0.92, 8)))
        strokes = [s1, np.vstack([a1, d1]), np.vstack([a2, d2])]

    elif ch == 'l':
        stem = np.column_stack((np.full(18, 0.45), np.linspace(0.12, 0.92, 18)))
        strokes = [stem]

    elif ch == 'a':
        t = np.linspace(0.2 * np.pi, 2.2 * np.pi, 20)
        circle = np.column_stack((0.5 + 0.28 * np.cos(t), 0.65 + 0.25 * np.sin(t)))
        stem = np.column_stack((np.full(12, 0.78), np.linspace(0.35, 0.92, 12)))
        strokes = [circle, stem]

    elif ch == 'c':
        c = np.column_stack(([0.75, 0.45, 0.28, 0.45, 0.75],
                             [0.32, 0.22, 0.55, 0.88, 0.82]))
        strokes = [get_cubic_spline(c, 20)]

    elif ch == 'e':
        bar = np.column_stack((np.linspace(0.25, 0.75, 10), np.full(10, 0.58)))
        t = np.linspace(0, 1.6 * np.pi, 22)
        curve = np.column_stack((0.5 + 0.28 * np.cos(t), 0.6 + 0.28 * np.sin(t)))
        strokes = [np.vstack([bar, curve])]

    return strokes


def get_expression_stroke_sequence(tokens: list, start_x: int, start_y: int, char_w: int = 28, char_h: int = 44) -> list:
    """
    Takes high-level math tokens and returns an ordered list of 2D stroke point arrays.
    """
    strokes_list = []
    curr_x = start_x
    rad_indices = []

    for tok in tokens:
        if tok == 'sqrt_start':
            rad_indices.append(curr_x)
            # Draw radical hook immediately at start
            hook = np.column_stack((np.linspace(curr_x, curr_x + 8, 8),
                                    np.linspace(start_y + char_h * 0.5, start_y + char_h * 0.6, 8)))
            down = np.column_stack((np.linspace(curr_x + 8, curr_x + 18, 12),
                                    np.linspace(start_y + char_h * 0.6, start_y + char_h * 1.05, 12)))
            up = np.column_stack((np.linspace(curr_x + 18, curr_x + 32, 16),
                                  np.linspace(start_y + char_h * 1.05, start_y - 8, 16)))
            rad_hook = np.vstack([hook, down, up])
            strokes_list.append(rad_hook)
            curr_x += int(char_w * 0.9)

        elif tok == 'sqrt_end':
            rad_start_x = rad_indices.pop()
            # Draw top overbar across the terms
            over = np.column_stack((np.linspace(rad_start_x + 32, curr_x + 6, 40),
                                    np.full(40, start_y - 8)))
            strokes_list.append(over)

        elif tok.startswith('sub_'):
            ch = tok[4:]
            w = int(char_w * 0.6)
            h = int(char_h * 0.6)
            y = start_y + int(char_h * 0.38)
            for s in get_raw_glyph_strokes(ch):
                pts = np.column_stack((curr_x + s[:, 0] * w, y + s[:, 1] * h))
                strokes_list.append(pts)
            curr_x += w + 4

        elif tok.startswith('sup_'):
            ch = tok[4:]
            w = int(char_w * 0.6)
            h = int(char_h * 0.6)
            y = start_y - int(char_h * 0.25)
            for s in get_raw_glyph_strokes(ch):
                pts = np.column_stack((curr_x + s[:, 0] * w, y + s[:, 1] * h))
                strokes_list.append(pts)
            curr_x += w + 4

        elif tok == 'space':
            curr_x += int(char_w * 0.5)

        else:
            for s in get_raw_glyph_strokes(tok):
                pts = np.column_stack((curr_x + s[:, 0] * char_w, start_y + s[:, 1] * char_h))
                strokes_list.append(pts)
            curr_x += char_w + 6

    return strokes_list
