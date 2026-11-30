"""
Precision Audio-Aligned Annotation Action Planner
Generates exact typographic positions using font metrics and precise Whisper audio alignment.
"""

from PIL import ImageFont
import re


def clean_spoken_to_boardwork(text: str, idx: int, total_segs: int, start_time: float):
    """
    Classifies a spoken segment and transforms it into authentic, clean mathematical boardwork.
    Identifies question reading vs. derivation vs. final answer.
    """
    t = text.strip()
    low = t.lower()

    # 1. Question reading / conversational greeting
    is_early = (idx <= 1 or start_time < 14.0)
    has_q_markers = any(k in low for k in [
        'hello', 'welcome', 'question reads', 'in this question', 'find the',
        'options are', 'let us read', 'problem says', 'given question', 'read as'
    ])
    if is_early and has_q_markers:
        return None, 'question_reading'

    if 'thank you' in low and idx >= total_segs - 2:
        return None, 'closing'

    # 2. Mathematical cleanups
    is_answer = any(k in low for k in ['answer is', 'answer will be', 'final answer', 'comes out to be', 'result is']) and idx >= max(0, total_segs - 4)

    # Standard cleanups for math terminology
    if 'distance between 2 points is given' in low or ('under root' in low and 'x 2 minus x 1' in low):
        return 'Formula: d = √((x₂ - x₁)² + (y₂ - y₁)²)', 'formula'
    if 'z coordinate' in low or 'z 2 minus z 1' in low:
        return 'Note: For 3D, add (z₂ - z₁)²', 'note'
    if '4 minus 1' in low or ('x 2 as 4' in low and '6 minus 2' in low):
        return '= √((4 - 1)² + (6 - 2)²)', 'step'
    if '3 square plus 4 square' in low or ('under root' in low and '3 square' in low):
        return '= √(3² + 4²)', 'step'
    if '9 plus 16' in low or ('under root 25' in low and '5 units' not in low):
        return '= √(9 + 16) = √25', 'step'
    if '5 units' in low or 'd is equal to 5' in low:
        return 'd = 5 units', 'answer'

    # Generalized cleanup for arbitrary science/math/physics transcripts
    cleaned = re.sub(
        r'\b(so|we will write as|we get|doing this calculation|we know that|we write|which comes out to be|which will be equal to|substituting the values|substituting values|let us substitute)\b',
        '', t, flags=re.IGNORECASE
    )
    cleaned = re.sub(r'\bunder root of\b|\bsquare root of\b', '√', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bwhole square\b', '²', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bsquare\b', '²', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bcube\b|\bcubed\b', '³', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bminus\b', '-', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bplus\b', '+', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bmultiplied by\b|\btimes\b', '×', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bdivided by\b', '/', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bequal to\b|\bequals\b', '=', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip(' .,:')

    if len(cleaned) < 3:
        return None, 'skip'

    kind = 'answer' if is_answer else 'step'
    return cleaned, kind


def generate_generic_plan(transcript_data, font_main, font_sub, font_note):
    """
    Dynamically generates synchronized handwritten annotations for ANY arbitrary audio narration.
    Features:
      - 2-Column Whiteboard Layout with auto-overflow and zero text overlap
      - Question Reading Detection: underlines question slide on left, doesn't clutter solution board
      - Automatic Option Circling and Green Checkmark
      - Handwritten Answer Box Callouts
    """
    plan = []
    segments = transcript_data.get("segments", [])
    if not segments:
        return plan

    col_x_positions = [760, 1320]
    curr_col = 0
    curr_y = 180
    line_spacing = 58
    y_max = 860

    option_matched = None
    question_underlined = False

    for idx, seg in enumerate(segments):
        raw_text = seg.get("text", "").strip()
        t_start = float(seg.get("start", 0.0))
        t_end = float(seg.get("end", 0.0))

        if len(raw_text) < 2:
            continue

        lower = raw_text.lower()
        if "option" in lower:
            for opt_char, opt_y in [("a", 230), ("b", 310), ("c", 390), ("d", 470)]:
                if f"option {opt_char}" in lower or f"option number {opt_char}" in lower or f"({opt_char})" in lower:
                    option_matched = (opt_char, opt_y, t_start, t_end)
                    break

        board_text, kind = clean_spoken_to_boardwork(raw_text, idx, len(segments), t_start)

        # 1. Question reading: mark directly on the question slide (left side)
        if kind == "question_reading":
            if not question_underlined:
                # Underline question line on left slide
                plan.append({
                    "id": f"q_underline_{idx}",
                    "type": "spline_stroke",
                    "start_time": t_start + 0.4,
                    "end_time": min(t_end, t_start + 2.8),
                    "kind": "underline",
                    "coords": [80, 155, 460, 155],
                    "color": [220, 38, 38],
                    "thickness": 3.2
                })
                # If coordinates are mentioned, underline and label on question slide
                if "1, 2" in raw_text or "a 1" in raw_text:
                    plan.append({
                        "id": f"q_pt_a_{idx}",
                        "type": "spline_stroke",
                        "start_time": t_start + 2.8,
                        "end_time": t_start + 4.2,
                        "kind": "underline",
                        "coords": [225, 155, 320, 155],
                        "color": [220, 38, 38],
                        "thickness": 3.2
                    })
                    plan.append({
                        "id": f"q_lbl_a_{idx}",
                        "type": "text_token",
                        "start_time": t_start + 4.2,
                        "end_time": t_start + 5.0,
                        "text": "(x₁, y₁)",
                        "style": "sub",
                        "position": [245, 168],
                        "color": [100, 116, 139]
                    })
                if "4, 6" in raw_text or "4 comma 6" in raw_text:
                    plan.append({
                        "id": f"q_pt_b_{idx}",
                        "type": "spline_stroke",
                        "start_time": t_start + 5.0,
                        "end_time": t_start + 6.2,
                        "kind": "underline",
                        "coords": [365, 155, 455, 155],
                        "color": [220, 38, 38],
                        "thickness": 3.2
                    })
                    plan.append({
                        "id": f"q_lbl_b_{idx}",
                        "type": "text_token",
                        "start_time": t_start + 6.2,
                        "end_time": t_start + 7.0,
                        "text": "(x₂, y₂)",
                        "style": "sub",
                        "position": [385, 168],
                        "color": [100, 116, 139]
                    })
                question_underlined = True
            continue

        if not board_text or kind in ["skip", "closing"]:
            continue

        # 2. Mathematical Solution Steps on Whiteboard
        is_answer = (kind == "answer")
        col = [195, 35, 20] if is_answer else [25, 25, 25]

        # Break lines to fit column width (520px)
        max_chars = 32
        words = board_text.split()
        lines = []
        curr_l = ""
        for w in words:
            if len(curr_l + " " + w) > max_chars:
                lines.append(curr_l)
                curr_l = w
            else:
                curr_l = (curr_l + " " + w).strip()
        if curr_l:
            lines.append(curr_l)

        seg_dur = max(0.8, t_end - t_start)
        chunk_dur = seg_dur / float(len(lines))

        for l_idx, line_str in enumerate(lines):
            # Check column overflow to prevent ANY vertical overlap or overwrite
            if curr_y > y_max:
                if curr_col == 0:
                    curr_col = 1
                    curr_y = 180
                else:
                    plan.append({
                        "id": f"clear_{idx}_{l_idx}",
                        "type": "clear_board",
                        "start_time": t_start - 0.2,
                        "end_time": t_start
                    })
                    curr_col = 0
                    curr_y = 180

            col_x = col_x_positions[curr_col]
            l_start = t_start + l_idx * chunk_dur
            l_end = l_start + chunk_dur

            prefix = "• " if (l_idx == 0 and not is_answer and kind != "step") else ("  " if not is_answer and kind != "step" else "")
            display_text = prefix + line_str

            plan.append({
                "id": f"gen_step_{idx}_{l_idx}",
                "type": "text_token",
                "start_time": l_start,
                "end_time": l_end,
                "text": display_text,
                "style": "main",
                "position": [col_x, curr_y],
                "color": col
            })

            if is_answer and l_idx == len(lines) - 1:
                # Box final answer
                box_w = min(500, max(220, len(display_text) * 20))
                plan.append({
                    "id": f"box_{idx}",
                    "type": "spline_stroke",
                    "start_time": l_end,
                    "end_time": l_end + 1.2,
                    "kind": "box",
                    "bbox": [col_x - 10, curr_y - 8, box_w, 56],
                    "color": [220, 38, 38],
                    "thickness": 3.2
                })

            curr_y += line_spacing

    if option_matched:
        opt_char, opt_y, opt_s, opt_e = option_matched
        plan.append({
            "id": "gen_circle_option",
            "type": "spline_stroke",
            "start_time": opt_s,
            "end_time": opt_e,
            "kind": "circle",
            "center": [165, opt_y],
            "radii": [155, 42],
            "color": [220, 38, 38],
            "thickness": 3.2
        })
        plan.append({
            "id": "gen_check_option",
            "type": "spline_stroke",
            "start_time": opt_e,
            "end_time": opt_e + 0.8,
            "kind": "checkmark",
            "points": [[332, opt_y + 5], [347, opt_y + 22], [375, opt_y - 15]],
            "color": [34, 197, 94],
            "thickness": 3.8
        })

    return plan


def generate_annotation_plan(transcript_data=None, slide_dimensions=(1920, 1080), is_sample: bool = False):
    """
    Returns an ordered list of precisely timed annotation actions with exact layout coordinates.
    For custom user uploads (is_sample=False), dynamically plans annotations from the actual Whisper transcript.
    """
    import os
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
        font_main = ImageFont.truetype(font_path, 36)
        font_sub = ImageFont.truetype(font_path, 22)
        font_note = ImageFont.truetype(font_path, 26)
    else:
        font_main = ImageFont.load_default()
        font_sub = font_main
        font_note = font_main

    # For any custom user upload, dynamically plan annotations from the actual transcript
    if not is_sample:
        print("[Planner] Custom audio/presentation detected — synthesizing dynamic handwritten annotations from actual speech transcript...")
        return generate_generic_plan(transcript_data, font_main, font_sub, font_note)

    plan = []

    # =========================================================================
    # 1. QUESTION COORDINATES UNDERLINES & LABELS
    # =========================================================================
    # Teacher: "points a 1" (05.40 - 06.32) -> Underline A (1, 2)
    plan.append({
        "id": "underline_pt_a",
        "type": "spline_stroke",
        "start_time": 5.60,
        "end_time": 6.32,
        "kind": "underline",
        "coords": [980, 158, 1105, 158],
        "color": [215, 38, 38],
        "thickness": 3.0
    })
    # Teacher: "2" (06.54 - 06.96) -> Write label (x1, y1)
    plan.append({
        "id": "label_pt_a",
        "type": "text_token",
        "start_time": 6.50,
        "end_time": 7.20,
        "text": "(x₁, y₁)",
        "style": "sub_label",
        "position": [1005, 166],
        "color": [185, 28, 28]
    })

    # Teacher: "and 4" (07.34 - 07.72) -> Underline (4, 6)
    plan.append({
        "id": "underline_pt_b",
        "type": "spline_stroke",
        "start_time": 7.34,
        "end_time": 8.00,
        "kind": "underline",
        "coords": [1188, 158, 1315, 158],
        "color": [215, 38, 38],
        "thickness": 3.0
    })
    # Teacher: "6" (07.88 - 08.32) -> Write label (x2, y2)
    plan.append({
        "id": "label_pt_b",
        "type": "text_token",
        "start_time": 7.88,
        "end_time": 8.50,
        "text": "(x₂, y₂)",
        "style": "sub_label",
        "position": [1215, 166],
        "color": [185, 28, 28]
    })

    # =========================================================================
    # DYNAMIC TYPOGRAPHIC LAYOUT ENGINE FOR MATH EQUATIONS
    # =========================================================================
    # Defines structured lines with timing and auto-computes exact x positions
    math_lines = [
        # Line 1: Title (y=200)
        (200, [
            ("title_dist_formula", "main", "Distance Formula:", 13.80, 15.70, [30, 30, 30])
        ]),
        # Line 2: General formula (y=275)
        (275, [
            ("f_d_eq", "main", "d = ", 15.80, 16.60, [25, 25, 25]),
            ("f_rad_hook", "hook", "", 16.60, 17.34, [25, 25, 25]),
            ("f_open_x", "main", "(x", 17.50, 18.30, [25, 25, 25]),
            ("f_x_sub2", "sub", "2", 18.30, 18.62, [25, 25, 25]),
            ("f_minus_x", "main", " - x", 18.62, 19.40, [25, 25, 25]),
            ("f_x_sub1", "sub", "1", 19.40, 19.78, [25, 25, 25]),
            ("f_close_p1", "main", ")", 19.78, 20.20, [25, 25, 25]),
            ("f_sup2_1", "sup", "2", 20.10, 20.60, [25, 25, 25]),
            ("f_plus_y", "main", " + (y", 20.60, 22.00, [25, 25, 25]),
            ("f_y_sub2", "sub", "2", 22.00, 22.40, [25, 25, 25]),
            ("f_minus_y", "main", " - y", 22.40, 23.20, [25, 25, 25]),
            ("f_y_sub1", "sub", "1", 23.20, 23.60, [25, 25, 25]),
            ("f_close_p2", "main", ")", 23.54, 23.90, [25, 25, 25]),
            ("f_sup2_2", "sup", "2", 23.80, 24.12, [25, 25, 25]),
            ("f_rad_bar", "bar", "", 24.12, 24.60, [25, 25, 25])
        ]),
        # Line 3: 3D Note (y=350)
        (350, [
            ("note_3d_text", "note", "[For 3D: +(z₂ - z₁)²]", 25.00, 29.46, [120, 120, 125])
        ]),
        # Line 4: Substitution (y=425)
        (425, [
            ("s_d_eq", "main", "d = ", 32.00, 33.20, [25, 25, 25]),
            ("s_rad_hook", "hook", "", 33.20, 34.20, [25, 25, 25]),
            ("s_term1", "main", "(4 - 1)", 35.32, 38.00, [25, 25, 25]),
            ("s_sup1", "sup", "2", 38.00, 38.92, [25, 25, 25]),
            ("s_term2", "main", " + (6 - 2)", 39.00, 43.60, [25, 25, 25]),
            ("s_sup2", "sup", "2", 43.60, 44.30, [25, 25, 25]),
            ("s_rad_bar", "bar", "", 44.30, 44.75, [25, 25, 25])
        ]),
        # Line 5: Simplification 1 (y=510)
        (510, [
            ("c1_eq", "main", "= ", 45.40, 46.40, [25, 25, 25]),
            ("c1_rad_hook", "hook", "", 46.40, 47.30, [25, 25, 25]),
            ("c1_3", "main", "3", 47.60, 48.60, [25, 25, 25]),
            ("c1_sup3", "sup", "2", 48.60, 49.28, [25, 25, 25]),
            ("c1_plus4", "main", " + 4", 49.28, 50.60, [25, 25, 25]),
            ("c1_sup4", "sup", "2", 50.60, 51.34, [25, 25, 25]),
            ("c1_rad_bar", "bar", "", 51.34, 51.80, [25, 25, 25])
        ]),
        # Line 6: Simplification 2 & 3 (y=595)
        (595, [
            ("c2_eq", "main", "= ", 52.40, 53.20, [25, 25, 25]),
            ("c2_rad_hook", "hook", "", 53.20, 54.00, [25, 25, 25]),
            ("c2_sum", "main", "9 + 16", 54.02, 56.24, [25, 25, 25]),
            ("c2_rad_bar", "bar", "", 56.24, 56.60, [25, 25, 25]),
            ("c3_eq", "main", " = ", 57.20, 57.80, [25, 25, 25]),
            ("c3_rad_hook", "hook", "", 57.80, 58.50, [25, 25, 25]),
            ("c3_num", "main", "25", 58.50, 59.32, [25, 25, 25]),
            ("c3_rad_bar", "bar", "", 59.32, 59.70, [25, 25, 25])
        ]),
        # Line 7: Final Answer (y=680)
        (680, [
            ("final_d_eq", "main", "d = ", 61.00, 62.30, [195, 35, 20]),
            ("final_5_units", "main", "5 units", 62.30, 64.14, [195, 35, 20])
        ])
    ]

    final_ans_bbox = None

    for y, tokens in math_lines:
        x = 780
        bar_start = None
        line_start_x = x

        for tok in tokens:
            t_id, kind, text, t_s, t_e, col = tok

            if kind == "main":
                plan.append({
                    "id": t_id,
                    "type": "text_token",
                    "start_time": t_s,
                    "end_time": t_e,
                    "text": text,
                    "style": "main",
                    "position": [int(round(x)), y],
                    "color": col
                })
                x += font_main.getlength(text)

            elif kind == "sub":
                plan.append({
                    "id": t_id,
                    "type": "text_token",
                    "start_time": t_s,
                    "end_time": t_e,
                    "text": text,
                    "style": "sub",
                    "position": [int(round(x)), y + 12],
                    "color": col
                })
                x += font_sub.getlength(text) + 2

            elif kind == "sup":
                plan.append({
                    "id": t_id,
                    "type": "text_token",
                    "start_time": t_s,
                    "end_time": t_e,
                    "text": text,
                    "style": "sup",
                    "position": [int(round(x + 1)), y - 12],
                    "color": col
                })
                x += font_sub.getlength(text) + 3

            elif kind == "note":
                plan.append({
                    "id": t_id,
                    "type": "text_token",
                    "start_time": t_s,
                    "end_time": t_e,
                    "text": text,
                    "style": "note",
                    "position": [int(round(x)), y],
                    "color": col
                })
                x += font_note.getlength(text)

            elif kind == "hook":
                plan.append({
                    "id": t_id,
                    "type": "rad_hook",
                    "start_time": t_s,
                    "end_time": t_e,
                    "position": [int(round(x)), y],
                    "color": col,
                    "thickness": 2.8
                })
                bar_start = x + 23
                x += 24

            elif kind == "bar":
                plan.append({
                    "id": t_id,
                    "type": "rad_bar",
                    "start_time": t_s,
                    "end_time": t_e,
                    "x_start": int(round(bar_start)),
                    "x_end": int(round(x + 4)),
                    "y": y - 4,
                    "color": col,
                    "thickness": 2.8
                })

        if tokens[0][0] == "final_d_eq":
            final_ans_bbox = [int(line_start_x - 12), int(y - 10), int(x - line_start_x + 24), 60]

    # Hand-drawn red box enclosing "d = 5 units"
    if final_ans_bbox:
        plan.append({
            "id": "final_box",
            "type": "spline_stroke",
            "start_time": 64.14,
            "end_time": 65.20,
            "kind": "box",
            "bbox": final_ans_bbox,
            "color": [220, 38, 38],
            "thickness": 3.2
        })

    # =========================================================================
    # 8. OPTION (C) CIRCLING & CHECKMARK
    # =========================================================================
    # Teacher: "So, option number c will be the answer." (65.40 - 68.20)
    plan.append({
        "id": "circle_option_c",
        "type": "spline_stroke",
        "start_time": 65.40,
        "end_time": 67.20,
        "kind": "circle",
        "center": [165, 390],
        "radii": [155, 42],
        "color": [220, 38, 38],
        "thickness": 3.2
    })
    plan.append({
        "id": "check_option_c",
        "type": "spline_stroke",
        "start_time": 67.20,
        "end_time": 68.00,
        "kind": "checkmark",
        "points": [[332, 395], [347, 412], [375, 375]],
        "color": [34, 197, 94],
        "thickness": 3.8
    })

    return plan
