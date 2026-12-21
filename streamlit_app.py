"""
삐뚤이 수학 교실 🤖
- 실수하는 로봇 '삐뚤이'의 오류 규칙을 찾아 가르쳐 주며 계산 원리를 배우는 초등 수학 웹 애플리케이션
- 실행: python -m streamlit run streamlit_app.py
"""

import random
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction

import streamlit as st


# =====================================================================
# 1. 공통 도구
# =====================================================================

def parse_answer(text):
    """학생이 입력한 답(자연수, 소수, 분수, 대분수)을 Fraction으로 바꾼다. 실패하면 None."""
    if text is None:
        return None
    s = str(text).strip().replace("，", ",").replace(",", "")
    s = " ".join(s.split())
    if not s:
        return None
    try:
        if "/" in s:
            if " " in s:
                whole, frac = s.split(" ", 1)
                num, den = frac.replace(" ", "").split("/")
                if int(den) == 0:
                    return None
                return Fraction(int(whole)) + Fraction(int(num), int(den))
            num, den = s.replace(" ", "").split("/")
            if int(den) == 0:
                return None
            return Fraction(int(num), int(den))
        return Fraction(Decimal(s.replace(" ", "")))
    except (ValueError, InvalidOperation, ZeroDivisionError):
        return None


def dec_str(d):
    """Decimal을 0.28, 1.2, 5 처럼 보기 좋게 바꾼다."""
    d = Decimal(d).normalize()
    s = format(d, "f")
    return s


def frac_tex(whole, num, den):
    """대분수/진분수 LaTeX"""
    if num == 0:
        return f"{whole}"
    if whole == 0:
        return rf"\dfrac{{{num}}}{{{den}}}"
    return rf"{whole}\dfrac{{{num}}}{{{den}}}"


def value_frac_tex(v, den):
    """분수 값 v를 분모 den 기준 대분수로 표시(약분하지 않음)"""
    total = v * den
    total = int(total)
    whole, num = divmod(total, den)
    return frac_tex(whole, num, den)


def align_right(lines):
    """세로셈: 오른쪽 끝을 맞춘다(삐뚤이 방식)."""
    width = max(len(x) for x in lines)
    return [x.rjust(width) for x in lines]


def align_point(nums):
    """세로셈: 소수점을 맞춘다(바른 방식)."""
    parts = []
    for n in nums:
        if "." in n:
            a, b = n.split(".")
        else:
            a, b = n, ""
        parts.append((a, b))
    wa = max(len(a) for a, _ in parts)
    wb = max(len(b) for _, b in parts)
    out = []
    for a, b in parts:
        if wb == 0:
            out.append(a.rjust(wa))
        elif b:
            out.append(a.rjust(wa) + "." + b.ljust(wb))
        else:
            out.append(a.rjust(wa) + " " + " " * wb)
    return out


def vertical_block(top, bottom, op, result, mode="right"):
    """세로셈 문자열 만들기"""
    if mode == "point":
        t, b, r = align_point([top, bottom, result])
    else:
        t, b, r = align_right([top, bottom, result])
    w = len(t)
    return "\n".join([
        "  " + t,
        f"{op} " + b,
        "-" * (w + 2),
        "  " + r,
    ])


# =====================================================================
# 2. 삐뚤이의 오류(버그) 정의
#    각 오류는 문제 만들기, 삐뚤이의 답, 바른 답, 화면 표시, 규칙 카드를 가진다.
# =====================================================================

# ---------- [3학년] 세 자리 수의 뺄셈 ----------

def _digits3(n):
    return [n // 100, (n // 10) % 10, n % 10]


def _needs_borrow(a, b):
    da, db = _digits3(a), _digits3(b)
    return da[2] < db[2] or da[1] < db[1]


def s_gen_bug(rng):
    while True:
        a = rng.randint(300, 999)
        b = rng.randint(100, a - 100)
        if _digits3(a)[0] > _digits3(b)[0] and _needs_borrow(a, b):
            return (a, b)


def s_gen_match(rng):
    while True:
        a = rng.randint(300, 999)
        b = rng.randint(100, a - 100)
        da, db = _digits3(a), _digits3(b)
        if all(x >= y for x, y in zip(da, db)) and da != db:
            return (a, b)


def s1_robot(p):
    a, b = p
    da, db = _digits3(a), _digits3(b)
    r = [abs(x - y) for x, y in zip(da, db)]
    return r[0] * 100 + r[1] * 10 + r[2]


def s2_robot(p):
    a, b = p
    da, db = _digits3(a), _digits3(b)
    r = []
    for x, y in zip(da, db):
        r.append(x + 10 - y if x < y else x - y)
    return r[0] * 100 + r[1] * 10 + r[2]


def s_correct(p):
    return p[0] - p[1]


def s_tex(p, ans=None):
    t = f"{p[0]} - {p[1]}"
    return t + (f" = {ans}" if ans is not None else "")


def s_vertical(p, ans, robot=True):
    return vertical_block(str(p[0]), str(p[1]), "-", str(ans), "right")


# ---------- [4학년] 분수의 덧셈과 뺄셈 ----------

def f1_gen_bug(rng):
    d = rng.randint(4, 9)
    while True:
        n1 = rng.randint(1, d - 2)
        n2 = rng.randint(1, d - 1 - n1)
        if n1 + n2 < d:
            return (n1, n2, d)


def f1_robot_parts(p):
    n1, n2, d = p
    return (0, n1 + n2, d + d)


def f1_robot(p):
    _, n, d = f1_robot_parts(p)
    return Fraction(n, d)


def f1_correct(p):
    n1, n2, d = p
    return Fraction(n1 + n2, d)


def f1_tex(p, ans_tex=None):
    n1, n2, d = p
    t = rf"\dfrac{{{n1}}}{{{d}}} + \dfrac{{{n2}}}{{{d}}}"
    return t + (f" = {ans_tex}" if ans_tex is not None else "")


def f1_robot_tex(p):
    w, n, d = f1_robot_parts(p)
    return frac_tex(w, n, d)


def f1_correct_tex(p):
    n1, n2, d = p
    return value_frac_tex(Fraction(n1 + n2, d), d)


def f2_gen_bug(rng):
    while True:
        d = rng.randint(4, 9)
        w1 = rng.randint(2, 6)
        w2 = rng.randint(1, w1 - 1)
        n1 = rng.randint(1, d - 2)
        n2 = rng.randint(n1 + 1, d - 1)
        return (w1, n1, w2, n2, d)


def f2_gen_match(rng):
    while True:
        d = rng.randint(4, 9)
        w1 = rng.randint(2, 6)
        w2 = rng.randint(1, w1 - 1)
        n2 = rng.randint(1, d - 2)
        n1 = rng.randint(n2 + 1, d - 1)
        return (w1, n1, w2, n2, d)


def f2_robot_parts(p):
    w1, n1, w2, n2, d = p
    return (w1 - w2, abs(n1 - n2), d)


def f2_robot(p):
    w, n, d = f2_robot_parts(p)
    return Fraction(w) + Fraction(n, d)


def f2_correct(p):
    w1, n1, w2, n2, d = p
    return (Fraction(w1) + Fraction(n1, d)) - (Fraction(w2) + Fraction(n2, d))


def f2_tex(p, ans_tex=None):
    w1, n1, w2, n2, d = p
    t = f"{frac_tex(w1, n1, d)} - {frac_tex(w2, n2, d)}"
    return t + (f" = {ans_tex}" if ans_tex is not None else "")


def f2_robot_tex(p):
    return frac_tex(*f2_robot_parts(p))


def f2_correct_tex(p):
    return value_frac_tex(f2_correct(p), p[4])


# ---------- [4학년] 소수의 덧셈과 뺄셈 ----------

def _dp(s):
    return len(s.split(".")[1]) if "." in s else 0


def d1_gen_bug(rng):
    while True:
        kind = rng.choice(["t_h", "n_t", "big_t_h"])
        if kind == "t_h":       # 0.3 + 0.25
            a = f"0.{rng.randint(1, 9)}"
            b = f"0.{rng.randint(1, 9)}{rng.randint(1, 9)}"
        elif kind == "n_t":     # 2 + 0.3
            a = f"{rng.randint(1, 9)}"
            b = f"0.{rng.randint(1, 9)}"
        else:                   # 1.2 + 0.35
            a = f"{rng.randint(1, 5)}.{rng.randint(1, 9)}"
            b = f"0.{rng.randint(1, 9)}{rng.randint(1, 9)}"
        p = (a, b) if rng.random() < 0.7 else (b, a)
        if d1_robot(p) != d1_correct(p):
            return p


def d1_gen_match(rng):
    while True:
        a = f"0.{rng.randint(1, 8)}"
        b = f"0.{rng.randint(1, 8)}"
        if a != b:
            return (a, b)


def d1_robot_dec(p):
    a, b = p
    dp = max(_dp(a), _dp(b))
    s = int(a.replace(".", "")) + int(b.replace(".", ""))
    return Decimal(s).scaleb(-dp)


def d1_robot(p):
    return Fraction(d1_robot_dec(p))


def d1_correct_dec(p):
    return Decimal(p[0]) + Decimal(p[1])


def d1_correct(p):
    return Fraction(d1_correct_dec(p))


def d1_tex(p, ans=None):
    t = f"{p[0]} + {p[1]}"
    return t + (f" = {ans}" if ans is not None else "")


def d1_vertical(p, ans, robot=True):
    return vertical_block(p[0], p[1], "+", ans, "right" if robot else "point")


def _dsplit(s):
    a, b = s.split(".")
    return [int(a), int(b[0]), int(b[1])]


def d2_gen_bug(rng):
    while True:
        x = rng.randint(0, 5)
        u = rng.randint(0, x)
        a = f"{x}.{rng.randint(0, 9)}{rng.randint(1, 9)}"
        b = f"{u}.{rng.randint(0, 9)}{rng.randint(1, 9)}"
        if Decimal(a) <= Decimal(b):
            continue
        da, db = _dsplit(a), _dsplit(b)
        if da[1] < db[1] or da[2] < db[2]:
            if d2_robot(( a, b)) != d2_correct((a, b)):
                return (a, b)


def d2_gen_match(rng):
    while True:
        x = rng.randint(0, 5)
        u = rng.randint(0, x)
        a = f"{x}.{rng.randint(1, 9)}{rng.randint(1, 9)}"
        b = f"{u}.{rng.randint(0, 9)}{rng.randint(1, 9)}"
        da, db = _dsplit(a), _dsplit(b)
        if all(p >= q for p, q in zip(da, db)) and a != b:
            return (a, b)


def d2_robot_dec(p):
    da, db = _dsplit(p[0]), _dsplit(p[1])
    r = [abs(x - y) for x, y in zip(da, db)]
    return Decimal(f"{r[0]}.{r[1]}{r[2]}")


def d2_robot(p):
    return Fraction(d2_robot_dec(p))


def d2_correct_dec(p):
    return Decimal(p[0]) - Decimal(p[1])


def d2_correct(p):
    return Fraction(d2_correct_dec(p))


def d2_tex(p, ans=None):
    t = f"{p[0]} - {p[1]}"
    return t + (f" = {ans}" if ans is not None else "")


def d2_vertical(p, ans, robot=True):
    a, b = p
    ans_s = format(Decimal(ans).quantize(Decimal("0.01")), "f")
    return vertical_block(a, b, "-", ans_s, "point")


# =====================================================================
# 2-1. 원리가 보이는 그림: 자릿값 표와 분수 막대
# =====================================================================

PLACE_NAMES = {2: ("백의 자리", "100"), 1: ("십의 자리", "10"), 0: ("일의 자리", "1"),
               -1: ("소수 첫째 자리", "0.1"), -2: ("소수 둘째 자리", "0.01")}


def pv_table(exps, rows, hl=(), title=""):
    """자릿값 표 HTML. rows = [(이름, {자리: 숫자}, 줄종류)], 줄종류: 'num' / 'res' / 'bad'"""
    head = "".join(
        f"<th style='padding:6px 10px; border:1px solid #cbd5e1; "
        f"background:{'#fde2e2' if e in hl else '#f1f5f9'}; font-size:0.8rem;'>"
        f"{PLACE_NAMES[e][0]}<br><span style='color:#64748b'>({PLACE_NAMES[e][1]})</span></th>"
        for e in exps)
    body = ""
    for label, cells, kind in rows:
        color = {"num": "#111827", "res": "#1d4ed8", "bad": "#dc2626"}[kind]
        top = "border-top:3px double #475569;" if kind in ("res", "bad") else ""
        tds = ""
        for e in exps:
            bg = "#fff5f5" if e in hl else "#ffffff"
            tds += (f"<td style='padding:6px 10px; border:1px solid #cbd5e1; {top} background:{bg}; "
                    f"text-align:center; font-size:1.3rem; font-weight:700; color:{color};'>"
                    f"{cells.get(e, '')}</td>")
        body += (f"<tr><td style='padding:6px 10px; border:1px solid #cbd5e1; {top} "
                 f"font-size:0.85rem; color:#334155; white-space:nowrap;'>{label}</td>{tds}</tr>")
    cap = f"<div style='font-weight:700; margin-bottom:6px;'>{title}</div>" if title else ""
    return (f"<div style='margin:8px 0 14px 0;'>{cap}<table style='border-collapse:collapse;'>"
            f"<tr><th style='border:1px solid #cbd5e1; background:#f1f5f9;'></th>{head}</tr>"
            f"{body}</table></div>")


def place_digits(num_str, written_dp=None):
    """수(문자열)를 자리별 숫자로. 소수점 아래는 쓴 자리까지만."""
    d = Decimal(num_str)
    dp = _dp(num_str) if written_dp is None else written_dp
    out = {}
    int_part = int(d)
    s = str(int_part)
    for k, ch in enumerate(reversed(s)):
        out[k] = ch
    if dp > 0:
        frac = format(d, "f").split(".")[1] if "." in format(d, "f") else ""
        frac = (frac + "0" * dp)[:dp]
        for k, ch in enumerate(frac):
            out[-(k + 1)] = ch
    return out


def robot_place_digits(num_str, last_exp):
    """삐뚤이 방식: 소수점을 무시하고 끝자리를 last_exp 자리에 맞춘다."""
    s = str(int(num_str.replace(".", "")))
    return {last_exp + k: ch for k, ch in enumerate(reversed(s))}


def exps_for(cells_list, low):
    high = max([0] + [max(c.keys()) for c in cells_list if c])
    return list(range(high, low - 1, -1))


def visual_d1(p, robot):
    a, b = p
    dp = max(_dp(a), _dp(b))
    if robot:
        ra, rb = robot_place_digits(a, -dp), robot_place_digits(b, -dp)
        res = place_digits(dec_str(d1_robot_dec(p)), dp)
        exps = exps_for([ra, rb, res], -dp)
        return pv_table(exps, [(a, ra, "num"), (b, rb, "num"), ("삐뚤이의 답", res, "bad")],
                        title="🤖 삐뚤이의 자릿값 표 (끝자리를 맞춤)")
    ca, cb = place_digits(a), place_digits(b)
    res = place_digits(dec_str(d1_correct_dec(p)), dp)
    exps = exps_for([ca, cb, res], -dp)
    return pv_table(exps, [(a, ca, "num"), (b, cb, "num"), ("바른 답", res, "res")],
                    title="✅ 바른 자릿값 표 (소수점을 맞춤)")


def _borrow_cols(top, bottom, exps):
    return {e for e in exps if int(top.get(e, "0") or 0) < int(bottom.get(e, "0") or 0)}


def visual_d2(p, robot):
    a, b = p
    ca, cb = place_digits(a), place_digits(b)
    if robot:
        res = place_digits(format(d2_robot_dec(p).quantize(Decimal("0.01")), "f"), 2)
    else:
        res = place_digits(format(d2_correct_dec(p).quantize(Decimal("0.01")), "f"), 2)
    exps = exps_for([ca, cb, res], -2)
    hl = _borrow_cols(ca, cb, exps)
    if robot:
        return pv_table(exps, [(a, ca, "num"), (b, cb, "num"), ("삐뚤이의 답", res, "bad")], hl,
                        title="🤖 삐뚤이의 자릿값 표 (빨간 칸: 위의 숫자가 더 작아요)")
    return pv_table(exps, [(a, ca, "num"), (b, cb, "num"), ("바른 답", res, "res")], hl,
                    title="✅ 바른 계산 (빨간 칸에서 받아내림: 0.1 1개 = 0.01 10개)")


def visual_s(robot_fn):
    def f(p, robot):
        a, b = p
        ca, cb = place_digits(str(a)), place_digits(str(b))
        val = robot_fn(p) if robot else s_correct(p)
        res = place_digits(str(val))
        exps = [2, 1, 0]
        hl = _borrow_cols(ca, cb, exps)
        if robot:
            return pv_table(exps, [(str(a), ca, "num"), (str(b), cb, "num"), ("삐뚤이의 답", res, "bad")],
                            hl, title="🤖 삐뚤이의 자릿값 표 (빨간 칸: 위의 숫자가 더 작아요)")
        return pv_table(exps, [(str(a), ca, "num"), (str(b), cb, "num"), ("바른 답", res, "res")],
                        hl, title="✅ 바른 계산 (빨간 칸에서 받아내림: 윗자리 1 = 10)")
    return f


def bar_html(colored, den, color="#60a5fa", width=280, crossed=0):
    """분수 막대: 전체 길이는 같고 칸 수(den)만 달라진다."""
    w = width / den
    cells = ""
    for i in range(den):
        if i < colored - crossed:
            bg, mark = color, ""
        elif i < colored:
            bg, mark = "#e5e7eb", "✕"
        else:
            bg, mark = "#ffffff", ""
        cells += (f"<div style='width:{w}px; height:26px; background:{bg}; border:1px solid #475569; "
                  f"box-sizing:border-box; font-size:12px; color:#dc2626; text-align:center; "
                  f"line-height:24px;'>{mark}</div>")
    return f"<div style='display:flex; margin:2px 0;'>{cells}</div>"


def bar_row(label, bars_html):
    return (f"<div style='display:flex; align-items:center; gap:12px; margin:4px 0;'>"
            f"<div style='width:150px; font-weight:700;'>{label}</div><div>{bars_html}</div></div>")


def visual_f1(p, robot):
    n1, n2, d = p
    html = "<div style='margin:8px 0 14px 0;'>"
    if robot:
        html += "<div style='font-weight:700; margin-bottom:6px;'>🤖 삐뚤이의 분수 막대</div>"
        html += bar_row(f"{n1}/{d}", bar_html(n1, d))
        html += bar_row(f"{n2}/{d}", bar_html(n2, d))
        html += bar_row(f"삐뚤이: {n1 + n2}/{2 * d}", bar_html(n1 + n2, 2 * d, "#f87171"))
        html += ("<div style='color:#475569; margin-top:6px;'>막대 길이는 같은데, 분모를 더하니 "
                 f"한 조각이 1/{d}에서 1/{2 * d}로 작아졌어요!</div>")
    else:
        html += "<div style='font-weight:700; margin-bottom:6px;'>✅ 바른 분수 막대</div>"
        html += bar_row(f"{n1}/{d}", bar_html(n1, d))
        html += bar_row(f"{n2}/{d}", bar_html(n2, d))
        html += bar_row(f"바른 답: {n1 + n2}/{d}", bar_html(n1 + n2, d, "#34d399"))
        html += (f"<div style='color:#475569; margin-top:6px;'>1/{d} 조각 {n1}개와 {n2}개를 합치면 "
                 f"1/{d} 조각 {n1 + n2}개! 조각의 크기(분모)는 그대로예요.</div>")
    return html + "</div>"


def visual_f2(p, robot):
    w1, n1, w2, n2, d = p
    html = "<div style='margin:8px 0 14px 0;'>"
    if robot:
        html += "<div style='font-weight:700; margin-bottom:6px;'>🤖 삐뚤이의 생각</div>"
        html += bar_row(f"{w1} {n1}/{d}의 분수 부분", bar_html(n1, d))
        html += bar_row(f"빼야 할 {n2}/{d}", bar_html(n2, d, "#f87171"))
        html += (f"<div style='color:#475569; margin-top:6px;'>1/{d} 조각이 {n1}개뿐인데 {n2}개를 빼야 해요. "
                 f"삐뚤이는 거꾸로 {n2} - {n1} = {n2 - n1}개라고 했어요. 정말 그래도 될까요?</div>")
    else:
        total = n1 + d
        html += "<div style='font-weight:700; margin-bottom:6px;'>✅ 바른 방법: 자연수 1을 조각으로 바꾸기</div>"
        html += bar_row(f"자연수 1 → {d}/{d}", bar_html(d, d, "#fbbf24"))
        html += bar_row(f"원래 {n1}/{d}", bar_html(n1, d))
        html += bar_row(f"{total}개 중 {n2}개 빼기", bar_html(total, total, "#34d399", width=280 * total / d,
                                                     crossed=n2))
        html += (f"<div style='color:#475569; margin-top:6px;'>{w1} {n1}/{d} = {w1 - 1} {total}/{d}로 바꾸면 "
                 f"1/{d} 조각이 {total}개! {n2}개를 빼면 {total - n2}개가 남아요.</div>")
    return html + "</div>"


VISUALS = {
    "S1": (visual_s(s1_robot), "빨간 칸을 보세요. 위의 숫자가 더 작은데, 삐뚤이는 어떻게 계산했나요?"),
    "S2": (visual_s(s2_robot), "빨간 칸에서 받아내림을 했다면, 10을 빌려준 왼쪽 칸의 숫자는 어떻게 되어야 할까요?"),
    "F1": (visual_f1, "분모를 더하면 막대 한 조각의 크기는 어떻게 되나요?"),
    "F2": (visual_f2, "1/조각이 부족할 때, 자연수 1을 조각으로 바꾸면 어떨까요?"),
    "D1": (visual_d1, "0.3의 3은 0.1이 3개라는 뜻이에요. 삐뚤이는 3을 어느 칸에 넣었나요?"),
    "D2": (visual_d2, "빨간 칸을 보세요. 위의 숫자가 더 작은데, 삐뚤이는 어떻게 계산했나요?"),
}


# =====================================================================
# 2-2. 도전 미션: 직접 만든 문제로 옛날 삐뚤이 시험하기
# =====================================================================

def parse_mixed(text):
    """'3 1/5', '2/7' → (자연수, 분자, 분모). 진분수 부분만 허용."""
    s = " ".join(str(text).strip().split())
    try:
        if " " in s:
            w, f = s.split(" ", 1)
            n, d = f.replace(" ", "").split("/")
            w, n, d = int(w), int(n), int(d)
        else:
            n, d = s.split("/")
            w, n, d = 0, int(n), int(d)
    except ValueError:
        return None
    if d < 2 or d > 20 or n < 1 or n >= d or w < 0 or w > 20:
        return None
    return (w, n, d)


def challenge_problem(bug_id, t1, t2):
    """학생이 입력한 두 수로 문제를 만든다. (문제, 오류메시지)"""
    import re
    if bug_id in ("S1", "S2"):
        try:
            a, b = int(t1), int(t2)
        except ValueError:
            return None, "세 자리 수를 입력해 주세요."
        if not (100 <= a <= 999 and 100 <= b <= 999):
            return None, "두 수 모두 세 자리 수(100~999)로 입력해 주세요."
        if a <= b:
            return None, "빼어지는 수(첫째 수)가 더 커야 해요."
        return (a, b), None
    if bug_id in ("D1", "D2"):
        pat = r"^\d(\.\d{1,2})?$"
        if not (re.match(pat, t1.strip()) and re.match(pat, t2.strip())):
            return None, "10보다 작은 소수 두 자리 수까지 입력해 주세요. (예: 0.3, 1.25, 4)"
        a, b = t1.strip(), t2.strip()
        if bug_id == "D1":
            return (a, b), None
        if Decimal(a) <= Decimal(b):
            return None, "빼어지는 수(첫째 수)가 더 커야 해요."
        q = lambda x: format(Decimal(x).quantize(Decimal("0.01")), "f")
        return (q(a), q(b)), None
    m1, m2 = parse_mixed(t1), parse_mixed(t2)
    if m1 is None or m2 is None:
        return None, "분수를 '2/7'이나 '3 1/5'처럼 입력해 주세요. (분자는 분모보다 작게)"
    if m1[2] != m2[2]:
        return None, "두 분수의 분모를 같게 해 주세요."
    if bug_id == "F1":
        if m1[0] or m2[0]:
            return None, "이 미션은 진분수(예: 2/7)로 만들어 주세요."
        return (m1[1], m2[1], m1[2]), None
    if m1[0] < 1 or m2[0] < 1:
        return None, "이 미션은 대분수(예: 3 1/5)로 만들어 주세요."
    p = (m1[0], m1[1], m2[0], m2[1], m1[2])
    if f2_correct(p) <= 0:
        return None, "빼어지는 수(첫째 수)가 더 커야 해요."
    return p, None


CHALLENGE_HINT = {
    "S1": ("예: 523", "예: 187"), "S2": ("예: 523", "예: 187"),
    "D1": ("예: 0.3", "예: 0.25"), "D2": ("예: 0.52", "예: 0.37"),
    "F1": ("예: 2/7", "예: 3/7"), "F2": ("예: 3 1/5", "예: 1 3/5"),
}


# ---------- 오류 사전 ----------

BUGS = {
    "S1": {
        "title": "큰 수에서 작은 수 빼기 오류",
        "gen_bug": s_gen_bug, "gen_match": s_gen_match,
        "robot": lambda p: Fraction(s1_robot(p)),
        "correct": lambda p: Fraction(s_correct(p)),
        "robot_tex": lambda p: str(s1_robot(p)),
        "correct_tex": lambda p: str(s_correct(p)),
        "problem_tex": s_tex,
        "vertical": lambda p, robot: s_vertical(p, s1_robot(p) if robot else s_correct(p)),
        "rules": [
            ("자리마다 위아래 두 수 중 큰 수에서 작은 수를 뺀다.", True),
            ("백의 자리 숫자만 계산하고 나머지는 그대로 쓴다.", False),
            ("두 수를 더해 버린다.", False),
            ("받아내림을 두 번씩 한다.", False),
        ],
        "rule_hint": "일의 자리를 볼까요? 523 - 187에서 삐뚤이는 3 - 7을 어떻게 계산했을까요? 위와 아래 중 어느 쪽에서 뺐는지 살펴보세요.",
        "predict_hint": "자리마다 위아래 숫자 중 더 큰 수에서 작은 수를 빼 보세요. 받아내림은 하지 않아요!",
        "cards": [
            ("빼어지는 수(위)의 숫자가 더 작으면, 윗자리에서 10을 받아내림하여 계산해요.", True,
             ""),
            ("자리마다 언제나 큰 수에서 작은 수를 빼요.", False,
             "그건 제가 원래 하던 방법인데요? 그럼 계속 틀리잖아요! 😵"),
            ("계산이 어려우면 일의 자리는 0으로 써요.", False,
             "0으로 쓰면 답이 더 엉망이 돼요... 🤔 위의 숫자가 작을 때 어떻게 해야 하는지 알려 주세요."),
        ],
        "fixed_msg": "위의 숫자가 작으면 윗자리에서 10을 받아내림해야 하는군요! 무조건 큰 수에서 작은 수를 빼면 안 돼요.",
        "match_question": "삐뚤이가 맞힌 문제는 받아내림이 필요한 문제였나요, 필요 없는 문제였나요?",
    },
    "S2": {
        "title": "받아내림하고 1을 안 빼는 오류",
        "gen_bug": s_gen_bug, "gen_match": s_gen_match,
        "robot": lambda p: Fraction(s2_robot(p)),
        "correct": lambda p: Fraction(s_correct(p)),
        "robot_tex": lambda p: str(s2_robot(p)),
        "correct_tex": lambda p: str(s_correct(p)),
        "problem_tex": s_tex,
        "vertical": lambda p, robot: s_vertical(p, s2_robot(p) if robot else s_correct(p)),
        "rules": [
            ("받아내림을 해서 10을 더해 주지만, 받아내림해 준 윗자리 숫자에서 1을 빼지 않는다.", True),
            ("자리마다 큰 수에서 작은 수를 뺀다.", False),
            ("받아내림할 때 10이 아니라 1을 더한다.", False),
            ("일의 자리만 정확히 계산한다.", False),
        ],
        "rule_hint": "삐뚤이의 일의 자리 답은 맞았어요! 그런데 그 윗자리는 왜 틀렸을까요? 받아내림해 준 자리의 숫자를 살펴보세요.",
        "predict_hint": "받아내림해서 10을 더해 계산하되, 윗자리 숫자는 그대로 둔 채 계산해 보세요.",
        "cards": [
            ("받아내림을 하면, 10을 빌려준 윗자리의 숫자는 1만큼 작아져요.", True, ""),
            ("받아내림을 하면 윗자리 숫자에 1을 더해요.", False,
             "1을 더하면... 답이 더 커져 버렸어요! 😵 빌려준 쪽은 어떻게 되어야 할까요?"),
            ("받아내림은 일의 자리에서만 해요.", False,
             "십의 자리에서도 받아내림이 필요할 때가 있던데요? 🤔"),
        ],
        "fixed_msg": "10을 빌려줬으니 윗자리는 1만큼 작아지는 거군요! 빌려준 만큼 갚아야 해요.",
        "match_question": "삐뚤이가 맞힌 문제는 받아내림이 필요한 문제였나요, 필요 없는 문제였나요?",
    },
    "F1": {
        "title": "분모끼리도 더하는 오류",
        "gen_bug": f1_gen_bug, "gen_match": None,
        "robot": f1_robot, "correct": f1_correct,
        "robot_tex": f1_robot_tex, "correct_tex": f1_correct_tex,
        "problem_tex": f1_tex,
        "vertical": None,
        "rules": [
            ("분자는 분자끼리, 분모는 분모끼리 더한다.", True),
            ("분자끼리만 더하고 분모는 그대로 쓴다.", False),
            ("분자와 분모를 곱한다.", False),
            ("큰 분수에서 작은 분수를 뺀다.", False),
        ],
        "rule_hint": "삐뚤이의 답에서 분모를 보세요. 문제의 분모와 비교하면 어떻게 바뀌었나요?",
        "predict_hint": "분자는 분자끼리 더하고, 분모도 분모끼리 더해 보세요.",
        "cards": [
            ("분모가 같은 분수의 덧셈은 단위분수가 몇 개인지 세는 것이에요. 그래서 분모는 그대로 두고 분자끼리만 더해요.", True, ""),
            ("분모와 분자를 모두 더해야 공평해요.", False,
             "그게 바로 제가 하던 방법이에요! 그런데 1/2 + 1/2가 2/4라면, 1/2이랑 똑같잖아요? 이상해요 😵"),
            ("분모끼리 곱하고 분자끼리 더해요.", False,
             "분모를 곱하면 조각이 더 작아지는데요...? 🤔 피자 조각의 크기는 그대로 아닌가요?"),
        ],
        "fixed_msg": "1/7이 2개, 1/7이 3개면 1/7이 5개! 조각의 크기(분모)는 그대로예요.",
        "match_question": "",
    },
    "F2": {
        "title": "대분수 뺄셈에서 분자를 거꾸로 빼는 오류",
        "gen_bug": f2_gen_bug, "gen_match": f2_gen_match,
        "robot": f2_robot, "correct": f2_correct,
        "robot_tex": f2_robot_tex, "correct_tex": f2_correct_tex,
        "problem_tex": f2_tex,
        "vertical": None,
        "rules": [
            ("자연수끼리 빼고, 분자는 언제나 큰 수에서 작은 수를 뺀다.", True),
            ("자연수 부분은 무시하고 분수 부분만 계산한다.", False),
            ("분모끼리도 뺀다.", False),
            ("자연수끼리 더한다.", False),
        ],
        "rule_hint": "빼는 분수의 분자가 더 클 때를 살펴보세요. 삐뚤이는 분자를 어느 쪽에서 어느 쪽으로 뺐나요?",
        "predict_hint": "자연수는 자연수끼리 빼고, 분자는 두 분자 중 큰 수에서 작은 수를 빼 보세요.",
        "cards": [
            ("빼어지는 분수의 분자가 더 작으면, 자연수에서 1을 받아내림하여 가분수로 바꾼 뒤 빼요.", True, ""),
            ("분자는 언제나 큰 수에서 작은 수를 빼요.", False,
             "그게 제 방법인데... 그러면 답이 진짜 답보다 커져요 😵"),
            ("분자를 뺄 수 없으면 0으로 써요.", False,
             "0으로 쓰면 빼야 할 만큼을 다 빼지 못했어요... 🤔"),
        ],
        "fixed_msg": "분자를 뺄 수 없을 때는 자연수 1을 분수로 바꿔서 받아내림하면 되는군요!",
        "match_question": "삐뚤이가 맞힌 문제는 빼어지는 분수의 분자가 더 컸나요, 작았나요?",
    },
    "D1": {
        "title": "끝자리를 맞추어 더하는 오류",
        "gen_bug": d1_gen_bug, "gen_match": d1_gen_match,
        "robot": d1_robot, "correct": d1_correct,
        "robot_tex": lambda p: dec_str(d1_robot_dec(p)),
        "correct_tex": lambda p: dec_str(d1_correct_dec(p)),
        "problem_tex": d1_tex,
        "vertical": lambda p, robot: d1_vertical(
            p, dec_str(d1_robot_dec(p)) if robot else dec_str(d1_correct_dec(p)), robot),
        "rules": [
            ("소수점을 무시하고 두 수의 끝자리를 맞추어 더한 뒤, 소수점 아래 자리 수가 많은 쪽에 맞춰 소수점을 찍는다.", True),
            ("소수점 아래 숫자만 더하고 자연수 부분은 버린다.", False),
            ("두 수를 더한 뒤 반올림한다.", False),
            ("소수점 앞의 숫자끼리만 더한다.", False),
        ],
        "rule_hint": "'세로셈으로 보기'를 눌러 삐뚤이가 두 수를 어떻게 줄 세웠는지 보세요. 소수점끼리 맞췄나요, 끝자리끼리 맞췄나요?",
        "predict_hint": "소수점은 잠깐 지우고, 끝자리를 맞춰 자연수처럼 더해 보세요. 그다음 소수점 아래 자리 수가 더 많은 쪽에 맞춰 소수점을 찍어요.",
        "cards": [
            ("소수점끼리 맞추어 쓰면 같은 자리 숫자끼리 줄을 서요. 0.1은 0.1끼리, 0.01은 0.01끼리 더해요.", True, ""),
            ("끝자리끼리 맞추어 쓰면 보기 좋아요.", False,
             "그게 제 방법이에요! 그런데 0.3의 3은 0.1이 3개, 0.25의 5는 0.01이 5개인데... 둘을 더해도 되나요? 😵"),
            ("소수점 아래 자리 수가 많은 수를 위에 써요.", False,
             "위에 쓰든 아래에 쓰든 줄을 서는 방법은 똑같은데요? 🤔 어디에 맞춰 줄을 서야 해요?"),
        ],
        "fixed_msg": "소수점끼리 맞추면 0.1은 0.1끼리, 0.01은 0.01끼리 더하게 돼요! 같은 자릿값끼리 더해야 하는군요.",
        "match_question": "삐뚤이가 맞힌 문제는 두 수의 소수점 아래 자리 수가 같았나요, 달랐나요?",
    },
    "D2": {
        "title": "소수 뺄셈에서 큰 수에서 작은 수를 빼는 오류",
        "gen_bug": d2_gen_bug, "gen_match": d2_gen_match,
        "robot": d2_robot, "correct": d2_correct,
        "robot_tex": lambda p: dec_str(d2_robot_dec(p)),
        "correct_tex": lambda p: dec_str(d2_correct_dec(p)),
        "problem_tex": d2_tex,
        "vertical": lambda p, robot: d2_vertical(
            p, d2_robot_dec(p) if robot else d2_correct_dec(p), robot),
        "rules": [
            ("자리마다 위아래 숫자 중 큰 수에서 작은 수를 뺀다.", True),
            ("소수점을 맞추지 않고 끝자리를 맞추어 뺀다.", False),
            ("소수 첫째 자리만 계산한다.", False),
            ("두 수를 더한다.", False),
        ],
        "rule_hint": "'세로셈으로 보기'에서 소수 둘째 자리를 보세요. 위의 숫자가 아래 숫자보다 작을 때 삐뚤이는 어떻게 했나요?",
        "predict_hint": "자리마다 위아래 숫자 중 큰 수에서 작은 수를 빼 보세요. 받아내림은 하지 않아요!",
        "cards": [
            ("소수에서도 자연수처럼, 위의 숫자가 작으면 윗자리에서 받아내림해요. 0.1 한 개는 0.01 열 개예요.", True, ""),
            ("소수는 받아내림을 하지 않아요.", False,
             "그럼 0.52 - 0.37에서 0.02 - 0.07은 어떻게 하죠? 😵"),
            ("자리마다 큰 수에서 작은 수를 빼요.", False,
             "그게 제가 원래 하던 방법인데요...? 🤔"),
        ],
        "fixed_msg": "소수도 받아내림을 하는군요! 0.1 한 개를 0.01 열 개로 바꾸면 돼요.",
        "match_question": "삐뚤이가 맞힌 문제는 받아내림이 필요한 문제였나요, 필요 없는 문제였나요?",
    },
}

COURSES = {
    "dec": {"name": "소수의 덧셈과 뺄셈", "grade": "4학년 2학기", "emoji": "🔢",
            "bugs": ["D1", "D2"], "placeholder": "예: 0.55",
            "desc": "0.3 + 0.25 = 0.28 ?! 소수점이 어디로 갔을까요?"},
    "frac": {"name": "분수의 덧셈과 뺄셈", "grade": "4학년 2학기", "emoji": "🍕",
             "bugs": ["F1", "F2"], "placeholder": "예: 5/7 또는 1 2/5",
             "desc": "2/7 + 3/7 = 5/14 ?! 피자 조각이 작아졌어요!"},
    "sub3": {"name": "세 자리 수의 뺄셈", "grade": "3학년 1학기", "emoji": "➖",
             "bugs": ["S1", "S2"], "placeholder": "예: 336",
             "desc": "523 - 187 = 464 ?! 받아내림은 어디로?"},
}

STEP_NAMES = {
    1: "🔍 오답 노트 살펴보기",
    2: "🧩 삐뚤이의 규칙 찾기",
    3: "🔮 삐뚤이처럼 생각하기",
    4: "🧑‍🏫 삐뚤이 가르치기",
    5: "⚡ 업그레이드 확인",
}


def make_bug_data(bug_id, seed):
    """오류 하나에 쓸 문제들을 미리 만든다(새로고침해도 바뀌지 않게)."""
    rng = random.Random(seed)
    bug = BUGS[bug_id]
    obs = [bug["gen_bug"](rng) for _ in range(3)]
    if bug["gen_match"] is not None:
        obs.append(bug["gen_match"](rng))
    else:
        obs.append(bug["gen_bug"](rng))
    # 같은 문제가 겹치지 않게
    uniq = []
    for p in obs:
        if p not in uniq:
            uniq.append(p)
    while len(uniq) < 4:
        p = bug["gen_bug"](rng)
        if p not in uniq:
            uniq.append(p)
    rng.shuffle(uniq)
    predict = bug["gen_bug"](rng)
    while predict in uniq:
        predict = bug["gen_bug"](rng)
    rule_order = list(range(len(bug["rules"])))
    rng.shuffle(rule_order)
    card_order = list(range(len(bug["cards"])))
    rng.shuffle(card_order)
    return {"obs": uniq, "predict": predict, "rule_order": rule_order,
            "card_order": card_order}


def make_exam(course_id, seed):
    rng = random.Random(seed)
    bugs = COURSES[course_id]["bugs"]
    probs = []
    order = [bugs[0], bugs[1], bugs[0]] if len(bugs) > 1 else bugs * 3
    for b in order:
        p = BUGS[b]["gen_bug"](rng)
        probs.append((b, p))
    return probs


# =====================================================================
# 3. 화면
# =====================================================================

def ss():
    return st.session_state


def init_state():
    defaults = {
        "stage": "start",
        "name": "",
        "course": None,
        "bug_idx": 0,
        "step": 1,
        "bug_data": {},
        "exam": None,
        "flash": None,
        "wrong": {},
        "hints": 0,
        "explain": {},
        "challenge": {},
        "predict_tries": 0,
        "reflection": "",
        "balloons_done": False,
        "seed": random.randint(1, 10 ** 6),
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_all():
    for k in list(st.session_state.keys()):
        del st.session_state[k]


def go_course_select():
    st.session_state.stage = "course"
    st.session_state.bug_idx = 0
    st.session_state.step = 1
    st.session_state.bug_data = {}
    st.session_state.exam = None
    st.session_state.balloons_done = False
    st.session_state.challenge = {}
    st.session_state.seed = random.randint(1, 10 ** 6)


def add_wrong(key):
    w = st.session_state.wrong
    w[key] = w.get(key, 0) + 1


def flash(kind, msg):
    st.session_state.flash = (kind, msg)


def show_flash():
    f = st.session_state.get("flash")
    if f:
        kind, msg = f
        getattr(st, kind)(msg)
        st.session_state.flash = None


def robot_say(msg):
    with st.chat_message("assistant", avatar="🤖"):
        st.markdown(msg)


def teacher_say(msg):
    with st.chat_message("user", avatar="🧑‍🏫"):
        st.markdown(msg)


def current_bug_id():
    course = COURSES[st.session_state.course]
    return course["bugs"][st.session_state.bug_idx]


def get_bug_data(bug_id):
    bd = st.session_state.bug_data
    if bug_id not in bd:
        seed = st.session_state.seed + sum(ord(c) for c in bug_id) * 7919
        bd[bug_id] = make_bug_data(bug_id, seed)
    return bd[bug_id]


def understanding():
    """삐뚤이 이해도(%)"""
    s = st.session_state
    if s.stage in ("start", "course") or s.course is None:
        return 0
    if s.stage == "done":
        return 100
    n = len(COURSES[s.course]["bugs"])
    total = n * 4 + 1
    if s.stage == "exam":
        done = n * 4
    else:
        done = s.bug_idx * 4 + (s.step - 1)
    return int(done / total * 100)


# ---------- 사이드바 ----------

def sidebar():
    s = st.session_state
    with st.sidebar:
        st.markdown("## 🤖 삐뚤이 수학 교실")
        if s.name:
            st.markdown(f"**지도 선생님:** {s.name}")
        if s.course:
            c = COURSES[s.course]
            st.markdown(f"**교실:** {c['emoji']} {c['name']} ({c['grade']})")
        if s.stage == "bug":
            st.markdown(f"**고치는 오류:** {s.bug_idx + 1} / {len(COURSES[s.course]['bugs'])}")
            st.markdown(f"**지금 단계:** {STEP_NAMES[s.step]}")
        elif s.stage == "exam":
            st.markdown("**지금 단계:** 📝 로봇 수학 자격시험")
        u = understanding()
        st.markdown(f"**삐뚤이 이해도** 🔋 {u}%")
        st.progress(u / 100)
        st.caption(f"힌트 사용: {s.hints}번 · 다시 생각하기: {sum(s.wrong.values())}번")
        st.divider()
        if s.stage not in ("start",):
            if st.button("🔁 다른 교실 고르기"):
                go_course_select()
                st.rerun()
        if st.button("🏠 처음으로"):
            reset_all()
            st.rerun()

        if s.course and s.stage in ("bug", "exam", "done"):
            with st.expander("🧑‍🏫 선생님용 바로 가기"):
                bugs = COURSES[s.course]["bugs"]
                labels = [f"오류 {i + 1}: {BUGS[b]['title']}" for i, b in enumerate(bugs)] + ["자격시험"]
                pick = st.selectbox("이동할 곳", labels, key="jump_pick")
                if st.button("이동하기", key="jump_go"):
                    idx = labels.index(pick)
                    if idx < len(bugs):
                        s.stage = "bug"
                        s.bug_idx = idx
                        s.step = 1
                        s.predict_tries = 0
                    else:
                        s.stage = "exam"
                    st.rerun()



# ---------- 입력 도우미 ----------

def input_guide(course_id):
    """입력 방법 안내 상자"""
    if course_id == "frac":
        st.info(
            "✏️ **분수는 이렇게 입력해요**\n\n"
            "| 이렇게 생긴 수 | 키보드로 입력 | 입력 방법 |\n"
            "|:---:|:---:|---|\n"
            r"| $\dfrac{5}{7}$ | `5/7` | 분자 → `/` → 분모 순서로 써요 |" "\n"
            r"| $2\dfrac{1}{5}$ | `2 1/5` | 자연수 → **한 칸 띄우기** → 분자 → `/` → 분모 |" "\n"
            "| $3$ | `3` | 자연수는 그냥 숫자만 써요 |\n\n"
            "💡 `/`(빗금)는 키보드 오른쪽 아래, 물음표(?)가 있는 키를 누르면 나와요. "
            "휴대폰·태블릿은 숫자 자판에서 찾아보세요."
        )
    elif course_id == "dec":
        st.info("✏️ **소수는 이렇게 입력해요:** 0.55 → `0.55`  \n"
                "💡 소수점은 키보드의 `.`(마침표) 키예요. 0.55를 `.55`처럼 써도 괜찮아요.")
    else:
        st.info("✏️ 답을 숫자로만 입력해요. 예: `336`")


def preview_tex(text):
    """입력한 글자를 수식 모양으로 바꿔 보여 준다. 알아볼 수 없으면 None."""
    import re
    s = " ".join(str(text or "").strip().split())
    if not s:
        return None
    m = re.fullmatch(r"(\d+) (\d+)\s*/\s*(\d+)", s)
    if m:
        w, n, d = m.groups()
        return rf"{w}\dfrac{{{n}}}{{{d}}}" if int(d) else None
    m = re.fullmatch(r"(\d+)\s*/\s*(\d+)", s)
    if m:
        n, d = m.groups()
        return rf"\dfrac{{{n}}}{{{d}}}" if int(d) else None
    if re.fullmatch(r"\d*\.?\d+", s):
        return s
    return None


def show_preview(text, course_id):
    """입력 칸 아래에 '내가 입력한 답'을 수식으로 보여 준다."""
    if not text or not str(text).strip():
        return
    tex = preview_tex(text)
    if tex is None:
        if course_id == "frac":
            st.caption("⚠️ 입력 모양을 확인해 주세요. 예: `5/7`, `2 1/5`")
        else:
            st.caption("⚠️ 숫자로 입력해 주세요.")
    elif course_id == "frac" or "/" in str(text):
        st.markdown(f"👀 내가 입력한 수: ${tex}$")


# ---------- 시작 화면 ----------

def page_start():
    st.title("🤖 삐뚤이 수학 교실")
    st.markdown("#### 실수하는 로봇을 가르치며 계산의 원리를 배워요")
    st.divider()
    robot_say(
        "안녕하세요! 저는 계산 로봇 **삐뚤이**예요. 🤖\n\n"
        "저는 계산을 엄청 빨리 해요. 그런데... 자꾸 틀린대요. 😢 "
        "다음 주에 **로봇 수학 자격시험**이 있는데, 이대로면 떨어질 거래요.\n\n"
        "저는 제가 **왜** 틀리는지 모르겠어요. 제 머릿속에는 저만의 규칙이 있거든요. "
        "선생님이 제 규칙을 찾아서 바르게 고쳐 주실 수 있나요?"
    )
    st.markdown("### 📋 선생님이 할 일")
    st.markdown(
        "1. 🔍 삐뚤이의 **오답 노트**를 채점해요.\n"
        "2. 🧩 삐뚤이가 어떤 **잘못된 규칙**으로 계산하는지 찾아요.\n"
        "3. 🔮 삐뚤이라면 어떤 답을 쓸지 **예측**해요.\n"
        "4. 🧑‍🏫 바른 방법을 **가르쳐** 주고, 왜 그런지 설명해요.\n"
        "5. 📝 삐뚤이와 함께 **자격시험**에 도전해요!"
    )
    name = st.text_input("선생님(나)의 이름을 입력하세요", key="name_box", max_chars=20)
    if st.button("👉 삐뚤이 만나러 가기", type="primary"):
        if not name.strip():
            st.warning("이름을 입력해 주세요!")
        else:
            st.session_state.name = name.strip()
            st.session_state.stage = "course"
            st.rerun()


# ---------- 교실 고르기 ----------

def page_course():
    st.title("🏫 어느 교실에서 가르칠까요?")
    robot_say(f"{st.session_state.name} 선생님, 저는 여러 교실에서 다 틀려요... 😅 어디부터 도와주실래요?")
    for cid, c in COURSES.items():
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"### {c['emoji']} {c['name']}")
                st.caption(f"{c['grade']} · 고칠 오류 {len(c['bugs'])}가지")
                st.markdown(c["desc"])
            with col2:
                st.write("")
                if st.button("입장", key=f"enter_{cid}", type="primary"):
                    st.session_state.course = cid
                    st.session_state.stage = "bug"
                    st.session_state.bug_idx = 0
                    st.session_state.step = 1
                    st.session_state.predict_tries = 0
                    st.rerun()


# ---------- 오류 고치기 단계 ----------

def badge(i):
    """문항 번호 배지"""
    return ("<span style='display:inline-block; background:#e8eefc; color:#1e3a8a; "
            "border-radius:8px; padding:2px 10px; font-weight:700; font-size:0.9rem; "
            f"margin-right:16px; vertical-align:middle;'>{i}번</span>")


def problem_line(bug, p, ans_tex):
    return f"${bug['problem_tex'](p, ans_tex)}$"


def page_bug():
    s = st.session_state
    course = COURSES[s.course]
    bug_id = current_bug_id()
    bug = BUGS[bug_id]
    data = get_bug_data(bug_id)

    st.title(f"{course['emoji']} {course['name']} 교실")
    st.markdown(f"**오류 {s.bug_idx + 1}.** {bug['title'] if s.step >= 3 else '삐뚤이의 비밀 규칙을 찾아라!'}")

    # 단계 표시
    parts = []
    for i in range(1, 6):
        label = STEP_NAMES[i]
        if i < s.step:
            parts.append(f"~~{label}~~ ✅")
        elif i == s.step:
            parts.append(f"**▶ {label}**")
        else:
            parts.append(f"<span style='color:gray'>{label}</span>")
    st.markdown(" &nbsp;→&nbsp; ".join(parts), unsafe_allow_html=True)
    st.divider()

    show_flash()

    if s.step == 1:
        step_observe(bug_id, bug, data)
    elif s.step == 2:
        step_rule(bug_id, bug, data)
    elif s.step == 3:
        step_predict(bug_id, bug, data)
    elif s.step == 4:
        step_teach(bug_id, bug, data)
    elif s.step == 5:
        step_upgrade(bug_id, bug, data)


def show_vertical(bug, p, robot=True, key=""):
    if bug["vertical"] is None:
        return
    with st.expander("세로셈으로 보기", expanded=False):
        st.code(bug["vertical"](p, robot), language=None)


def step_observe(bug_id, bug, data):
    robot_say("제 숙제예요! 열심히 풀었어요. 맞았는지 채점해 주세요! ✏️")
    st.markdown("#### 🔍 삐뚤이의 답이 맞으면 ⭕, 틀리면 ❌를 고르세요.")
    st.caption("필요하면 공책에 직접 계산해 보세요.")
    marks = []
    for i, p in enumerate(data["obs"]):
        with st.container(border=True):
            c1, c2 = st.columns([3, 2])
            with c1:
                st.markdown(badge(i + 1) + problem_line(bug, p, bug["robot_tex"](p)),
                            unsafe_allow_html=True)
                show_vertical(bug, p, robot=True, key=f"obs{i}")
            with c2:
                m = st.segmented_control("채점", ["⭕ 맞음", "❌ 틀림"],
                                         key=f"obs_{bug_id}_{i}", label_visibility="collapsed")
                marks.append(m)
    if st.button("채점 결과 확인하기", type="primary", key=f"obs_check_{bug_id}"):
        if any(m is None for m in marks):
            st.warning("모든 문제를 채점해 주세요!")
            return
        wrong_items = []
        for i, (p, m) in enumerate(zip(data["obs"], marks)):
            truth = bug["robot"](p) == bug["correct"](p)
            said = m.startswith("⭕")
            if truth != said:
                wrong_items.append(i + 1)
        if wrong_items:
            add_wrong(f"{bug_id}_observe")
            st.error(f"{', '.join(map(str, wrong_items))}번 채점을 다시 확인해 보세요. "
                     "공책에 직접 계산해서 삐뚤이의 답과 비교해 볼까요?")
        else:
            n_right = sum(1 for p in data["obs"] if bug["robot"](p) == bug["correct"](p))
            if n_right > 0:
                flash("success", f"정확하게 채점했어요! 삐뚤이는 {len(data['obs'])}문제 중 {n_right}문제를 맞혔네요. "
                                 "맞힌 문제와 틀린 문제는 무엇이 다를까요?")
            else:
                flash("success", "정확하게 채점했어요! 삐뚤이가 모두 틀렸네요. 그런데 틀린 방식이 모두 비슷하지 않나요?")
            s = st.session_state
            s.step = 2
            st.rerun()


def step_rule(bug_id, bug, data):
    robot_say("제가 틀렸다고요? 😳 저는 제 규칙대로 했을 뿐인데... 제 규칙이 뭔지 맞혀 보세요!")
    st.markdown("#### 📒 삐뚤이의 오답 노트")
    for i, p in enumerate(data["obs"]):
        ok = bug["robot"](p) == bug["correct"](p)
        mark = "⭕" if ok else "❌"
        st.markdown(f"{mark} " + badge(i + 1) + problem_line(bug, p, bug["robot_tex"](p)),
                    unsafe_allow_html=True)
        show_vertical(bug, p, robot=True, key=f"rule{i}")
    if bug.get("match_question") and any(bug["robot"](p) == bug["correct"](p) for p in data["obs"]):
        st.info("💡 생각해 보기: " + bug["match_question"])

    st.markdown("#### 🧩 삐뚤이는 어떤 규칙으로 계산했을까요?")
    options = [bug["rules"][i][0] for i in data["rule_order"]]
    pick = st.radio("규칙 고르기", options, index=None, key=f"rule_{bug_id}",
                    label_visibility="collapsed")
    c1, c2 = st.columns([1, 1])
    with c1:
        check = st.button("이 규칙이 맞을까?", type="primary", key=f"rule_check_{bug_id}")
    with c2:
        hint = st.button("💡 힌트 보기", key=f"rule_hint_{bug_id}")
    if hint:
        st.session_state.hints += 1
        st.info(bug["rule_hint"])
    if check:
        if pick is None:
            st.warning("규칙을 하나 골라 주세요!")
            return
        idx = options.index(pick)
        if bug["rules"][data["rule_order"][idx]][1]:
            flash("success", "정답! 삐뚤이의 비밀 규칙을 찾아냈어요. 🕵️")
            st.session_state.step = 3
            st.session_state.predict_tries = 0
            st.rerun()
        else:
            add_wrong(f"{bug_id}_rule")
            st.error("음... 그 규칙으로 계산하면 삐뚤이의 답이 나오지 않아요. 그 규칙대로 1번 문제를 계산해 볼까요?")


def step_predict(bug_id, bug, data):
    s = st.session_state
    p = data["predict"]
    robot_say("제 규칙을 찾았다고요? 그럼 제가 이 문제를 풀면 답을 뭐라고 쓸지도 아시겠네요? 😏")
    st.markdown("#### 🔮 삐뚤이라면 답을 뭐라고 쓸까요?")
    st.markdown(f"## ${bug['problem_tex'](p, None)} = \\;?$")
    st.caption("바른 답이 아니라, **삐뚤이의 잘못된 규칙대로** 계산한 답을 써야 해요!")
    input_guide(s.course)
    ans = st.text_input("삐뚤이의 답 (입력하고 Enter)", key=f"pred_{bug_id}",
                        placeholder=COURSES[s.course]["placeholder"])
    show_preview(ans, s.course)
    if st.button("예측 확인하기", type="primary", key=f"pred_check_{bug_id}"):
        v = parse_answer(ans)
        if v is None:
            st.warning("답을 알맞은 모양으로 입력해 주세요. 위의 '입력 방법' 표를 확인해 보세요! "
                       + COURSES[s.course]["placeholder"])
        elif v == bug["robot"](p):
            flash("success", "정확해요! 삐뚤이의 생각을 완전히 꿰뚫어 봤어요. 🔮 "
                             f"(참고로 바른 답은 ${bug['correct_tex'](p)}$ 예요.)")
            s.step = 4
            st.rerun()
        else:
            s.predict_tries += 1
            add_wrong(f"{bug_id}_predict")
            if v == bug["correct"](p):
                st.error("그건 바른 답이에요! 우리는 지금 삐뚤이가 쓸 **틀린 답**을 예측하는 중이에요.")
            else:
                st.error("삐뚤이는 그렇게 쓰지 않을 것 같아요. 다시 생각해 볼까요?")
    if s.predict_tries >= 2:
        st.info("💡 힌트: " + bug["predict_hint"])
    if s.predict_tries >= 3:
        st.info(f"삐뚤이의 답은 ${bug['robot_tex'](p)}$ 이었어요. 왜 그런 답이 나왔는지 생각해 보고 다음으로 넘어가요.")
        if st.button("다음으로 넘어가기", key=f"pred_skip_{bug_id}"):
            s.step = 4
            st.rerun()


def bug_example(bug, data):
    """삐뚤이가 틀린 문제 하나"""
    for p in data["obs"]:
        if bug["robot"](p) != bug["correct"](p):
            return p
    return data["obs"][0]


def step_teach(bug_id, bug, data):
    s = st.session_state
    robot_say("제 규칙이 틀렸다는 건 알겠어요. 그럼 **어떻게** 해야 하나요? 그리고 **왜** 그렇게 해야 하나요? 🤔")
    ex = bug_example(bug, data)
    vis, question = VISUALS[bug_id]
    with st.container(border=True):
        st.markdown("#### 🔬 원리 돋보기: 삐뚤이 머릿속 들여다보기")
        st.markdown(problem_line(bug, ex, bug["robot_tex"](ex)))
        st.markdown(vis(ex, True), unsafe_allow_html=True)
        st.info("💭 " + question)
    st.markdown("#### 🧑‍🏫 삐뚤이에게 줄 가르침 카드를 고르세요.")
    options = [bug["cards"][i][0] for i in data["card_order"]]
    pick = st.radio("가르침 카드", options, index=None, key=f"card_{bug_id}",
                    label_visibility="collapsed")
    st.markdown("#### ✍️ 왜 그렇게 해야 하는지 삐뚤이에게 내 말로 설명해 주세요.")
    explain = st.text_area("설명", key=f"explain_{bug_id}", label_visibility="collapsed",
                           placeholder="예: 삐뚤아, 0.3의 3은 0.1이 3개라는 뜻이고 ...")
    if st.button("삐뚤이에게 가르치기", type="primary", key=f"teach_{bug_id}"):
        if pick is None:
            st.warning("가르침 카드를 하나 골라 주세요!")
            return
        if len(explain.strip()) < 5:
            st.warning("삐뚤이가 이해할 수 있게 이유를 조금 더 자세히 써 주세요!")
            return
        idx = options.index(pick)
        text, ok, reaction = bug["cards"][data["card_order"][idx]]
        if ok:
            s.explain[bug_id] = explain.strip()
            flash("success", "삐뚤이가 고개를 끄덕여요! 🤖💡 업그레이드를 시작합니다...")
            s.step = 5
            st.rerun()
        else:
            add_wrong(f"{bug_id}_teach")
            robot_say(reaction)
            st.error("삐뚤이가 아직 헷갈려 해요. 다른 카드를 골라 볼까요?")


def step_upgrade(bug_id, bug, data):
    s = st.session_state
    robot_say(f"이제 알겠어요! {bug['fixed_msg']} ✨\n\n아까 틀렸던 문제를 다시 풀어 볼게요!")
    probs = data["obs"] + [data["predict"]]
    for i, p in enumerate(probs):
        before = bug["robot_tex"](p)
        after = bug["correct_tex"](p)
        changed = bug["robot"](p) != bug["correct"](p)
        line = f"✅ ${bug['problem_tex'](p, after)}$"
        if changed:
            line += f"  &nbsp;&nbsp; <span style='color:gray'>(전에는 ${before}$ 이라고 썼어요)</span>"
        st.markdown(line, unsafe_allow_html=True)
    st.success("⚡ 삐뚤이 업그레이드 완료!")
    if s.explain.get(bug_id):
        teacher_say(f"**{s.name} 선생님의 설명:** {s.explain[bug_id]}")

    ex = bug_example(bug, data)
    vis, _ = VISUALS[bug_id]
    with st.container(border=True):
        st.markdown("#### 🔬 원리 돋보기: 업그레이드 전과 후")
        st.markdown(problem_line(bug, ex, bug["correct_tex"](ex)))
        st.markdown(vis(ex, True), unsafe_allow_html=True)
        st.markdown(vis(ex, False), unsafe_allow_html=True)

    challenge_box(bug_id, bug)

    bugs = COURSES[s.course]["bugs"]
    if s.bug_idx + 1 < len(bugs):
        if st.button("👉 다음 오류 고치러 가기", type="primary", key=f"next_{bug_id}"):
            s.bug_idx += 1
            s.step = 1
            s.predict_tries = 0
            st.rerun()
    else:
        if st.button("📝 로봇 수학 자격시험 보러 가기", type="primary", key=f"to_exam_{bug_id}"):
            s.stage = "exam"
            st.rerun()


def challenge_box(bug_id, bug):
    """도전 미션: 직접 문제를 만들어 옛날 삐뚤이 시험하기"""
    s = st.session_state
    done = s.challenge.setdefault(bug_id, [])
    with st.expander("🏆 도전 미션: 옛날 삐뚤이 시험하기 (빨리 끝낸 사람!)", expanded=False):
        st.markdown(
            "삐뚤이의 **옛날 규칙**이 들어 있는 시뮬레이터예요. 직접 문제를 만들어서 시험해 보세요.\n\n"
            f"- 🎯 미션 1: 옛날 삐뚤이가 **틀리는** 문제 만들기 {'✅' if 'wrong' in done else ''}\n"
            f"- 🍀 미션 2: 옛날 삐뚤이가 **우연히 맞히는** 문제 만들기 {'✅' if 'lucky' in done else ''}"
        )
        op = "+" if bug_id in ("D1", "F1") else "-"
        h1, h2 = CHALLENGE_HINT[bug_id]
        if s.course == "frac":
            input_guide(s.course)
        c1, c2, c3 = st.columns([5, 1, 5])
        with c1:
            t1 = st.text_input("첫째 수", key=f"ch1_{bug_id}", placeholder=h1)
            show_preview(t1, s.course)
        with c2:
            st.markdown(f"<div style='font-size:1.6rem; text-align:center; padding-top:26px;'>{op}</div>",
                        unsafe_allow_html=True)
        with c3:
            t2 = st.text_input("둘째 수", key=f"ch2_{bug_id}", placeholder=h2)
            show_preview(t2, s.course)
        if st.button("옛날 삐뚤이에게 풀게 하기", key=f"ch_go_{bug_id}"):
            p, err = challenge_problem(bug_id, t1, t2)
            if err:
                st.warning(err)
            else:
                r, c = bug["robot"](p), bug["correct"](p)
                st.markdown(f"🤖 옛날 삐뚤이: ${bug['problem_tex'](p, bug['robot_tex'](p))}$")
                st.markdown(f"✅ 바른 답: ${bug['problem_tex'](p, bug['correct_tex'](p))}$")
                if r != c:
                    if "wrong" not in done:
                        done.append("wrong")
                    st.success("🎯 옛날 삐뚤이가 틀렸어요! 미션 1 성공! 어떤 조건일 때 틀리는지 말해 볼까요?")
                else:
                    if "lucky" not in done:
                        done.append("lucky")
                    st.success("🍀 옛날 삐뚤이가 우연히 맞혔어요! 미션 2 성공! 왜 이번에는 맞았을까요?")
        if bug_id == "F1":
            st.caption("💡 생각해 보기: 이 오류에서 미션 2가 가능할까요? 불가능하다면 그 이유는 무엇일까요?")


# ---------- 자격시험 ----------

def page_exam():
    s = st.session_state
    course = COURSES[s.course]
    if s.exam is None:
        s.exam = make_exam(s.course, s.seed + 424242)
    st.title("📝 로봇 수학 자격시험")
    show_flash()
    robot_say("드디어 시험이에요! 떨려요... 😬 선생님도 같이 풀어서 제 답이 맞는지 확인해 주세요!")
    st.markdown("#### 선생님이 먼저 바른 답을 구해 주세요.")
    input_guide(s.course)
    answers = []
    for i, (b, p) in enumerate(s.exam):
        bug = BUGS[b]
        c1, c2 = st.columns([2, 2])
        with c1:
            st.markdown(badge(i + 1) + f"${bug['problem_tex'](p, None)} = \\;?$",
                        unsafe_allow_html=True)
        with c2:
            a = st.text_input(f"{i + 1}번 답", key=f"exam_{i}", placeholder=course["placeholder"],
                              label_visibility="collapsed")
            show_preview(a, s.course)
            answers.append(a)
    if st.button("삐뚤이 답과 맞춰 보기", type="primary", key="exam_check"):
        vals = [parse_answer(a) for a in answers]
        if any(v is None for v in vals):
            st.warning("모든 문제의 답을 알맞은 형태로 입력해 주세요. " + course["placeholder"])
            return
        wrong = [i + 1 for i, ((b, p), v) in enumerate(zip(s.exam, vals)) if v != BUGS[b]["correct"](p)]
        if wrong:
            add_wrong("exam")
            st.error(f"{', '.join(map(str, wrong))}번은 선생님의 답과 삐뚤이의 답이 달라요! "
                     "삐뚤이에게 가르쳐 준 방법으로 다시 계산해 볼까요?")
        else:
            lines = [f"**{i + 1}번** ${BUGS[b]['problem_tex'](p, BUGS[b]['correct_tex'](p))}$ ✅"
                     for i, (b, p) in enumerate(s.exam)]
            flash("success", "선생님의 답과 삐뚤이의 답이 모두 같아요! 🎯\n\n" + "\n\n".join(lines))
            s.stage = "done"
            st.rerun()


# ---------- 완료 ----------

def build_report():
    s = st.session_state
    course = COURSES[s.course]
    lines = [
        "🤖 삐뚤이 수학 교실 - 지도 보고서",
        f"작성 시각: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"지도 선생님: {s.name}",
        f"교실: {course['name']} ({course['grade']})",
        "",
    ]
    for i, b in enumerate(course["bugs"]):
        bug = BUGS[b]
        lines.append(f"[오류 {i + 1}] {bug['title']}")
        tries = {k.split('_', 1)[1]: v for k, v in s.wrong.items() if k.startswith(b + "_")}
        lines.append(f"  - 다시 생각한 횟수: 채점 {tries.get('observe', 0)} / 규칙 {tries.get('rule', 0)} / "
                     f"예측 {tries.get('predict', 0)} / 가르치기 {tries.get('teach', 0)}")
        lines.append(f"  - 내가 삐뚤이에게 한 설명: {s.explain.get(b, '(없음)')}")
        ch = s.challenge.get(b, [])
        lines.append(f"  - 도전 미션: 틀리는 문제 만들기 {'성공' if 'wrong' in ch else '-'} / "
                     f"우연히 맞히는 문제 만들기 {'성공' if 'lucky' in ch else '-'}")
        lines.append("")
    lines.append(f"자격시험 다시 풀기: {s.wrong.get('exam', 0)}번")
    lines.append(f"힌트 사용: {s.hints}번")
    lines.append("")
    lines.append(f"[되돌아보기] {s.reflection or '(작성하지 않음)'}")
    return "\n".join(lines)


def page_done():
    s = st.session_state
    course = COURSES[s.course]
    if not s.balloons_done:
        st.balloons()
        s.balloons_done = True
    st.title("🎉 자격시험 합격!")
    show_flash()
    robot_say(f"{s.name} 선생님 덕분에 합격했어요! 이제 저는 틀린 이유를 알아요. 정말 고마워요! 🤖💖")
    st.markdown(
        f"""
<div style="border:4px double #d4a017; border-radius:16px; padding:24px; text-align:center; background:#fffbea;">
<div style="font-size:28px; font-weight:bold;">🏅 로봇 수학 자격증 🏅</div>
<div style="font-size:18px; margin-top:12px;">계산 로봇 <b>삐뚤이</b>는</div>
<div style="font-size:18px;"><b>{course['name']}</b> 자격시험에 합격하였습니다.</div>
<div style="font-size:16px; margin-top:12px;">지도 선생님: <b>{s.name}</b></div>
<div style="font-size:14px; color:gray; margin-top:8px;">{datetime.now().strftime('%Y년 %m월 %d일')}</div>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown("### 🪞 되돌아보기")
    with st.form("reflection_form"):
        text = st.text_area(
            "삐뚤이를 가르치면서 새롭게 알게 된 점이나, 나도 비슷하게 실수한 적이 있었는지 써 보세요.",
            value=s.reflection)
        if st.form_submit_button("✍️ 되돌아보기 저장하기"):
            s.reflection = (text or "").strip()
            st.success("저장했어요! 이제 보고서를 내려받을 수 있어요.")

    st.markdown("### 📥 지도 보고서")
    report = build_report()
    kwargs = dict(label="📥 지도 보고서 내려받기", data=report.encode("utf-8"),
                  file_name="bbittul_report.txt", mime="text/plain", key="report_dl")
    try:
        # 누를 때 화면을 다시 그리지 않게 해서 '파일 없음' 오류를 막는다(Streamlit 새 버전)
        st.download_button(on_click="ignore", **kwargs)
    except Exception:
        st.download_button(**kwargs)
    with st.expander("보고서 내용 보기 (오른쪽 위 복사 버튼으로 복사할 수 있어요)"):
        st.code(report, language=None)
    st.info("💡 **알고 있나요?** 실수에는 규칙이 있는 경우가 많아요. 수학 교육 연구자들은 학생들의 계산 실수를 "
            "'버그(bug)'라고 부르며 어떤 규칙으로 틀리는지 연구했어요. 오늘 여러분이 한 일이 바로 그 연구예요!")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔁 다른 교실에서 가르치기"):
            go_course_select()
            st.rerun()
    with c2:
        if st.button("🏠 처음으로", key="done_home"):
            reset_all()
            st.rerun()


# =====================================================================
# 4. 실행
# =====================================================================

def main():
    st.set_page_config(page_title="삐뚤이 수학 교실", page_icon="🤖", layout="centered")
    init_state()
    sidebar()
    stage = st.session_state.stage
    if stage == "start":
        page_start()
    elif stage == "course":
        page_course()
    elif stage == "bug":
        page_bug()
    elif stage == "exam":
        page_exam()
    elif stage == "done":
        page_done()


if __name__ == "__main__":
    main()
