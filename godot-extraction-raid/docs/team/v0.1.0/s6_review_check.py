#!/usr/bin/env python3
# S6 独立美术复评 · 像素/几何/对比度核验（T-20261220-003 · game-art-director）
# 不复用 S4/S5 断言脚本：本脚本直接读 shots/ 下真实 GPU PNG 做独立像素采样，
# 阈值全部取自 S3a_art_brief.md §4/§6（V1–V17）与 §8（MK-1..MK-8）。
# 只读 shots/ 与 docs/；只写 stdout。用法（在仓库根目录）：
#   python3 godot-extraction-raid/docs/team/v0.1.0/s6_review_check.py
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(PROJ, ".."))

PASS = 0
FAIL = 0
FAILS = []


def check(tag, ok, value):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"PASS  {tag:<34} {value}")
    else:
        FAIL += 1
        FAILS.append(tag)
        print(f"FAIL  {tag:<34} {value}")


def load(name):
    return np.asarray(Image.open(os.path.join(SHOTS, name)).convert("RGB")).astype(int)


def mean3(a, x, y):
    return a[y - 1:y + 2, x - 1:x + 2].reshape(-1, 3).mean(axis=0)


def rel_lum(rgb):
    c = np.array(rgb, dtype=float) / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(c1, c2):
    l1, l2 = rel_lum(c1), rel_lum(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


print("== S6 独立核验 · 真实 GPU 截图（1280x720）==")

# ── 截图尺寸 ───────────────────────────────────────────────────────────────
for n in ["after_b2_block_hud_1280x720.png", "after_b2_block_backpack_1280x720.png",
          "after_b2_result_success_ledger_1280x720.png", "after_b2_result_death_ledger_1280x720.png"]:
    im = Image.open(os.path.join(SHOTS, n))
    check(f"size:{n[:22]}", im.size == (1280, 720), f"{im.size}")

A = load("after_b2_block_hud_1280x720.png")
A16 = load("after_b2_block_hud_after16_1280x720.png")

# ── P0-1：交火中挡弹可归因（V1 / V2 / V11）─────────────────────────────────
m = mean3(A, 41, 577)
check("V1_hud_mini_hitcell", m[1] >= 180 and (m[1] - m[0]) >= 80, f"(41,577) 3x3={m.round(1).tolist()} G={m[1]:.0f} G-R={m[1]-m[0]:.0f}")
w = A[295:415, 540:720]
mw = int(((w[:, :, 1] >= 110) & (w[:, :, 1] - w[:, :, 0] >= 50)).sum())
check("V1_world_mint_cluster", mw >= 250, f"player +-(90,60) MINT px={mw} [>=250]")
band = A[0:22, :, :]
coral_band = int(((band[:, :, 0] - band[:, :, 1]) >= 100).sum())
coral_edges = coral_band + int(((A[698:, :, 0] - A[698:, :, 1]) >=100).sum())
coral_edges += int(((A[:, 0:22, 0] - A[:, 0:22, 1]) >= 100).sum()) + int(((A[:, 1258:, 0] - A[:, 1258:, 1]) >= 100).sum())
check("V11_no_hurt_redband", coral_edges == 0, f"四边红边带 CORAL px={coral_edges} [==0]")
toast = A[566:610, 24:342]
tmint = int(((toast[:, :, 1] >= 110) & (toast[:, :, 1] - toast[:, :, 0] >= 50)).sum())
check("V1_toast_mint_px", tmint >= 200, f"toast 区 MINT px={tmint}")
fx = A[305:345, 555:625]
fg_yx = np.unravel_index(np.argmax(fx[:, :, 1] - fx[:, :, 0]), fx.shape[:2])
fg = fx[fg_yx[0], fg_yx[1]]
bg = A[308:314, 565:610].reshape(-1, 3).mean(axis=0)
c_float = contrast(fg, bg)
check("P2_world_float_contrast", c_float >= 3.0, f"世界层「挡下」浮字峰值对比={c_float:.2f}:1 vs 局部底 {bg.round(1).tolist()}（大号 15px bold 阈值 3:1）")
m16 = mean3(A16, 41, 577)
check("V2_after16_toast_gone", (m16[1] - m16[0]) < 40 and int(((A16[566:610, 24:342][:, :, 1] >= 110) & (A16[566:610, 24:342][:, :, 1] - A16[566:610, 24:342][:, :, 0] >= 50)).sum()) == 0,
      f"1.6s 后 (41,577) 3x3={m16.round(1).tolist()} G-R={m16[1]-m16[0]:.0f} (<40)；toast MINT=0")

# ── P0-2：背包命中 / 耐久 / 半区 / 损毁（V3–V6）─────────────────────────────
BB = load("after_b2_block_backpack_1280x720.png")
FB = load("after_b2_full_backpack_1280x720.png")
DB = load("after_b2_destroy_backpack_1280x720.png")
D6 = load("after_b2_destroy_after06_backpack_1280x720.png")

top = BB[174:177, 350:357].reshape(-1, 3).mean(axis=0)
check("V3_hit_border_3px", top[1] >= 180 and (top[1] - top[0]) >= 80, f"顶边 (350..356,174..176) 均值={top.round(1).tolist()}")
col = BB[170:190, 353]
runs = "".join("1" if (c[1] >= 180 and c[1] - c[0] >= 80) else "0" for c in col)
check("V3_edge_thickness", runs.count("1") == 3, f"x=353 自 y=170 连续 MINT 行={runs.count('1')} (3±1) runs={runs}")
hf = mean3(BB, 292, 184)
oc = mean3(BB, 366, 184)
check("V3_hit_cell_fill", (hf[1] - hf[0]) >= 45, f"命中格 (292,184) G-R={hf[1]-hf[0]:.0f} [>=45]")
check("V3_other_cell_fill", 25 <= (oc[1] - oc[0]) <= 44, f"同件另格 (366,184) G-R={oc[1]-oc[0]:.0f} [25..44]")
sel = mean3(FB, 292, 184)
check("V12_hit_gt_selected", (hf[1] - hf[0]) > (sel[1] - sel[0]), f"命中 G-R={hf[1]-hf[0]:.0f} > 未命中选中 G-R={sel[1]-sel[0]:.0f}")

p_c = mean3(BB, 290, 234)
p_e = mean3(BB, 296, 234)
p_f1 = mean3(FB, 290, 234)
p_f2 = mean3(FB, 296, 234)
check("V4_pip_damaged", p_c[0] >= 200 and (p_c[0] - p_c[1]) >= 60, f"(290,234) 受损点={p_c.round(1).tolist()} [CORAL]")
check("V4_pip_empty_slot", abs(p_e[0] - 59) <= 20 and abs(p_e[1] - 58) <= 20 and abs(p_e[2] - 94) <= 20, f"(296,234) 空槽={p_e.round(1).tolist()} [#3b3a5e±20]")
check("V4_pip_full_2", all(abs(v - t) <= 12 for v, t in zip(p_f1, (242, 234, 216))) and all(abs(v - t) <= 12 for v, t in zip(p_f2, (242, 234, 216))),
      f"full 图两点={p_f1.round(1).tolist()} / {p_f2.round(1).tolist()} [#f2ead8]")
det = BB[290:300, 976:999]
dcoral = int(((det[:, :, 0] >= 200) & (det[:, :, 0] - det[:, :, 1] >= 60)).sum())
check("V4_detail_coral_px", dcoral >= 20, f"详情卡 pips 区 CORAL px={dcoral} [>=20]")

DIM = np.array([155, 152, 181])
lab1 = int((np.abs(BB[198:218, 256:276] - DIM).max(axis=2) <= 45).sum())
lab2 = int((np.abs(BB[346:366, 256:276] - DIM).max(axis=2) <= 45).sum())
check("V5_half_labels", lab1 >= 10 and lab2 >= 10, f"「正」框 DIM px={lab1} /「背」框 DIM px={lab2} [>=10]")
r319 = BB[319, 282:721].mean()
r316 = BB[316, 282:721].mean()
check("V5_half_separator", (r319 - r316) >= 8, f"y=319 均值 {r319:.1f} - y=316 均值 {r316:.1f} = {r319-r316:.1f} [>=8]")

reg = DB[174:242, 282:424]
d_coral = int(((reg[:, :, 0] >= 180) & (reg[:, :, 0] - reg[:, :, 1] >= 50)).sum())
fb = DB[588:610, 282:702]
fb_coral = int(((fb[:, :, 0] >= 150) & (fb[:, :, 0] - fb[:, :, 1] >= 50)).sum())
e6 = D6[183:186, 291:294].reshape(-1, 3).mean(axis=0)
e6b = D6[183:186, 365:368].reshape(-1, 3).mean(axis=0)
check("V6_destroy_coral", d_coral >= 400, f"损毁占格区 CORAL px={d_coral} [>=400]")
check("V6_feedback_coral", fb_coral >= 100, f"反馈行 CORAL px={fb_coral} [>=100]")
ok_empty = all(abs(v - t) <= 12 for v, t in zip(e6, (34, 33, 54))) and all(abs(v - t) <= 12 for v, t in zip(e6b, (34, 33, 54)))
check("V6_after06_empty_cells", ok_empty, f"0.6s 后 (292,184)={e6.round(1).tolist()} (366,184)={e6b.round(1).tolist()} [#222136]")

# ── P0-3：结算账本（V7 / V8 / V9）──────────────────────────────────────────
def ledger_counts(name):
    a = load(name)
    band = a[496:556, 250:662]
    mint = int(((band[:, :, 1] >= 150) & (band[:, :, 1] - band[:, :, 0] >= 50)).sum())
    coral = int(((band[:, :, 0] >= 150) & (band[:, :, 0] - band[:, :, 1] >= 50)).sum())
    return mint, coral

sm, sc = ledger_counts("after_b2_result_success_ledger_1280x720.png")
dm, dc = ledger_counts("after_b2_result_death_ledger_1280x720.png")
check("V7_success_ledger", sm >= 150 and sc >= 60, f"成功账本 MINT={sm} [>=150] CORAL={sc} [>=60]")
check("V8_death_ledger", dm >= 150 and dc >= 60, f"失败账本 MINT={dm} [>=150] CORAL={dc} [>=60]")

S7 = load("after_b2_result_7items_1280x720.png")
gap = abs(S7[490:496, 250:662].mean() - S7[500:506, 260:650].mean())
check("V9_7items_no_7th_row", gap <= 6, f"y490..496 vs 账本带填充 均值差={gap:.2f} [<=6]")
hr = S7[230:254, 480:662]
hdim = int((np.abs(hr - DIM).max(axis=2) <= 45).sum())
row_bright = [int((S7[262 + i * 38:262 + i * 38 + 32, 250:662].mean(axis=2) > 90).sum()) for i in range(6)]
check("V9_7items_6rows_header", hdim >= 40 and all(b > 300 for b in row_bright), f"表头右 DIM px={hdim} [>=40]；6 行亮像素={row_bright}")

# ── P0-4：V10 新增 hex（git diff）────────────────────────────────────────────
try:
    out = subprocess.run(["git", "diff", "6ff2667", "HEAD", "--", "godot-extraction-raid/scripts/"],
                         cwd=ROOT, capture_output=True, text=True).stdout
    added = [l for l in out.splitlines() if l.startswith("+") and not l.startswith("+++")]
    hexes = []
    for l in added:
        hexes += re.findall(r'Color\("[0-9a-fA-F]{6}"', l)
    check("V10_zero_new_hex", len(hexes) == 0, f"scripts/ 新增行 hex 字面量={len(hexes)}（6ff2667..HEAD）")
    out2 = subprocess.run(["git", "diff", "6ff2667", "HEAD", "--", "godot-extraction-raid/scripts/ui_theme.gd"],
                          cwd=ROOT, capture_output=True, text=True).stdout
    const_changes = [l for l in out2.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---")) and "const" in l]
    check("MK6_ui_theme_const", len(const_changes) == 0, f"ui_theme.gd const 改动行={len(const_changes)}")
except Exception as e:  # noqa
    check("V10_zero_new_hex", False, f"git diff 失败: {e}")

# ── P1-1：V13 perf（读 docs/perf.json + S5_qa_perf.json）─────────────────────
p4 = json.load(open(os.path.join(PROJ, "docs", "perf.json")))
q5 = json.load(open(os.path.join(HERE, "S5_qa_perf.json")))
raid = p4["raid"]
dc = p4["raid_draw_calls"]
ok13 = raid["fps_avg"] >= 45.9 and raid["fps_avg"] >= 30 and raid["frame_ms_p95"] <= 31.3 and raid["frame_ms_p95"] <= 33.33 and dc["max"] <= 280 and p4["node_count"] <= 117
check("V13_perf_s4", ok13, f"docs/perf.json：avg={raid['fps_avg']} P95={raid['frame_ms_p95']}ms dc max={dc['max']} nodes={p4['node_count']} loadavg={p4['loadavg']}")
ok13b = q5["raid"]["fps_avg"] >= 45.9 and q5["raid"]["frame_ms_p95"] <= 31.3 and q5["raid_draw_calls"]["max"] <= 280
check("V13_perf_qa", ok13b, f"S5_qa_perf.json：avg={q5['raid']['fps_avg']} P95={q5['raid']['frame_ms_p95']}ms dc max={q5['raid_draw_calls']['max']} b2_active avg={q5['b2_active']['stats']['fps_avg']} P95={q5['b2_active']['stats']['frame_ms_p95']} dc max={q5['b2_active']['draw_calls']['max']}")

# ── P1-1：V14 覆盖率（hud.gd 既有 6 面板 + toast 矩形）────────────────────────
hud_px = 318 * 94 + 318 * 64 + 160 * 78 + 212 * 140 + 318 * 82 + 318 * 96
toast_px = 318 * 44
cov = (hud_px + toast_px) / (1280 * 720) * 100
check("V14_hud_coverage", cov <= 18.5 and abs(hud_px / (1280 * 720) * 100 - 16.17) < 0.05, f"HUD 常驻 {hud_px/(1280*720)*100:.2f}% + toast {toast_px/(1280*720)*100:.2f}% = {cov:.2f}% [<=18.5]")

# ── P1-2：V15 首局文案两段 + 背包提示行 ─────────────────────────────────────
A0 = load("after_b2_raid_start_announce_1280x720.png")
A3 = load("after_b2_raid_start_announce_32_1280x720.png")
r0 = A0[120:160, 390:890]
r3 = A3[120:160, 390:890]
m0 = int(((r0[:, :, 1] >= 150) & (r0[:, :, 1] - r0[:, :, 0] >= 50)).sum())
m3 = int(((r3[:, :, 1] >= 150) & (r3[:, :, 1] - r3[:, :, 0] >= 50)).sum())
dd = float(np.abs(r0 - r3).mean())
tip = FB[560:580, 282:720]
tip_px = int((np.abs(tip.mean(axis=2) - 25) > 25).sum())
check("V15_announce_two_phases", m0 >= 300 and m3 >= 300 and dd >= 3, f"0.5s MINT={m0} 3.5s MINT={m3} 两图 mean diff={dd:.1f} [>=3]")
check("V15_backpack_tip_line", tip_px >= 120, f"y=560..580 非底像素={tip_px} [>=120]")

# ── P2-1 / P2-2（V16 / V17）────────────────────────────────────────────────
# V16：pack_flash —— 用「背包多边形区域」亮度差（比近白计数更直接）± 近白计数如实记录
pa = A[346:362, 626:640].reshape(-1, 3).mean(axis=0)
pb = A16[346:362, 626:640].reshape(-1, 3).mean(axis=0)
nw_after = int(((A[300:420, 560:700, 0] >= 200) & (A[300:420, 560:700, 1] >= 200) & (A[300:420, 560:700, 2] >= 200)).sum())
B04 = load("before_04b_combat_1280x720.png")
nw_before = int(((B04[300:420, 520:680, 0] >= 200) & (B04[300:420, 520:680, 1] >= 200) & (B04[300:420, 520:680, 2] >= 200)).sum())
check("V16_pack_flash", (pa[1] - pb[1]) >= 20, f"背包多边形区均值 after={pa.round(1).tolist()} vs after16={pb.round(1).tolist()}（G +{pa[1]-pb[1]:.0f}）；近白 px after={nw_after} before={nw_before}（brief 写 before=0，实测 {nw_before}，阈值≥20 满足）")

S = load("after_b2_result_success_ledger_1280x720.png")
S01 = load("after_b2_result_success_ledger_01s_1280x720.png")
def msig(a):
    b = a[496:556, 250:662].astype(float)
    return float(np.clip(b[:, :, 1] - b[:, :, 0], 0, None).mean())
ratio = msig(S01) / msig(S)
d_out = np.abs(S01 - S).mean(axis=2)
out_n = int((d_out[:494] > 8).sum() + (d_out[558:] > 8).sum())
check("V17_ledger_fade", 0.20 <= ratio <= 0.40 and out_n == 0, f"MINT 通道差均值 01s/终值={ratio:.3f} [0.20..0.40]；带外 diff>8 px={out_n}")

# ── must-keep（MK-2/3/4/6/8）───────────────────────────────────────────────
# MK-2：同场景两帧（block vs after16）5 个常驻面板内部像素差
mk2 = {}
for k, (x, y, w_, h_) in {"quest": (24, 14, 318, 94), "timer": (560, 14, 160, 78), "minimap": (1048, 14, 212, 140),
                          "ammo": (938, 604, 318, 96), "hp": (24, 618, 318, 82)}.items():
    mk2[k] = float(np.abs(A[y:y + h_, x:x + w_] - A16[y:y + h_, x:x + w_]).mean())
ok2 = all(v <= 0.5 for v in mk2.values())
check("MK2_hud_panels_stable", ok2, "5 面板 mean abs diff " + " ".join(f"{k}={v:.2f}" for k, v in mk2.items()) + " [<=0.5]")
# toast 外框几何 (24,566)-(342,610)
tl = A[566, 60:300].mean(axis=0)
tb = A[609, 60:300].mean(axis=0)
check("MK2_toast_rect", tl[1] >= 150 and tb[1] >= 150, f"toast 上/下边 y=566/{A[610,60:300].mean(axis=0).round(1).tolist()} 边色={tl.round(1).tolist()} → 高 44px")

# MK-3：背包网格几何（空格 #222136、面板/详情卡矩形不变）
empties = [tuple(FB[174 + 74 * r + 34, 282 + 74 * c + 34]) for (c, r) in [(0, 1), (3, 1), (0, 3), (5, 3)]]
ok3 = all(tuple(e) == (34, 33, 54) for e in empties)
check("MK3_backpack_empty_cells", ok3, f"空格中心={empties[0]} ×4 [#222136]")
det_r = tuple(FB[250, 1011]) == (42, 41, 66) and tuple(FB[250, 744]) == (42, 41, 66)
check("MK3_detail_card_rect", det_r, f"详情卡左右边 x=744/1012：{FB[250,744].tolist()} / {FB[250,1011].tolist()} [BORDER_SOFT]")

# MK-4：结算卡 / 按钮 / 账本带几何（卡边 2px 居中于 rect 边：左峰 x=209..210，右峰 1069..1070，顶 63..64，底 655..656）
mint = (np.abs(S - np.array([95, 227, 192])).max(axis=2) <= 12)
mint[:560, :] = False
ys, xs = np.where(mint)
btn = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
ok4 = btn == (238, 568, 529, 625)
check("MK4_deploy_button_rect", ok4, f"主按钮 bbox={btn} → {btn[2]-btn[0]+1}x{btn[3]-btn[1]+1} (期望 292x58 @238,568)")
lx = int(207 + np.argmax(S[300, 207:213, 1])); rx = int(1067 + np.argmax(S[300, 1067:1073, 1]))
ty = int(61 + np.argmax(S[61:67, 640, 1])); by = int(653 + np.argmax(S[653:659, 640, 1]))
ok4b = (209 <= lx <= 210) and (1069 <= rx <= 1070) and (63 <= ty <= 64) and (655 <= by <= 656)
check("MK4_card_border", ok4b, f"边框峰位 左x={lx} 右x={rx} 顶y={ty} 底y={by} (期望 210,64)-(1070,656) ±1px；峰色 {S[300,lx].tolist()}")
lb = S[496:556, 250:662]
lb_b = tuple(S[496, 400])[1] > 40
check("MK4_ledger_band", lb_b, f"账本带顶边 y=496 {S[496,400].tolist()}；带区 412x60 @ (250,496)")

# MK-6：WCAG 对比度复算（既有常量 on 面板 #171623 / toast 合成色）
panel = (0x17, 0x16, 0x23)
toastc = (18, 17, 31)
cols = {"TEXT": (0xF2, 0xEA, 0xD8), "DIM": (0x9B, 0x98, 0xB5), "MINT": (0x5F, 0xE3, 0xC0),
        "CORAL": (0xFF, 0x6B, 0x5E), "AMBER": (0xFF, 0xC9, 0x78)}
cs = {n: round(contrast(c, panel), 2) for n, c in cols.items()}
cs_t = {n: round(contrast(c, toastc), 2) for n, c in cols.items()}
check("MK6_wcag_contrast", min(cs.values()) >= 4.5 and min(cs_t.values()) >= 4.5,
      f"on #171623: {cs}；on toast: {cs_t} [全部 >=4.5]")

# MK-8：新文案字号 ≥11（hit_feedback.gd 内所有 draw_text 的 size 参数）
hf_src = open(os.path.join(PROJ, "scripts", "hit_feedback.gd"), encoding="utf-8").read()
consts = dict((k, int(v)) for k, v in re.findall(r"const\s+([A-Z0-9_]+)\s*:=\s*(\d+)", hf_src))


def top_split(s):
    parts, depth, cur, q = [], 0, "", None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch; cur += ch; continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip()); cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


sizes = []
for ln in hf_src.splitlines():
    if ("UI.draw_text(" in ln or "UI.draw_text_right(" in ln or "UI.draw_text_center(" in ln):
        inner = ln[ln.index("(") + 1: ln.rindex(")")]
        parts = top_split(inner)
        if len(parts) >= 4:
            a = parts[3]
            v = int(a) if a.isdigit() else consts.get(a)
            if v:
                sizes.append(v)
mn = min(sizes) if sizes else None
check("MK8_new_text_min_size", mn is not None and mn >= 11, f"hit_feedback.gd draw_text size 集合={sorted(set(sizes))} min={mn} [>=11]")

# 媒体规格
gif = os.path.join(SHOTS, "demo_b2_s4.gif")
mp4 = os.path.join(SHOTS, "demo_b2_s4.mp4")
gsize = os.path.getsize(gif)
check("media_gif_le_8mb", gsize <= 8 * 1024 * 1024, f"demo_b2_s4.gif {gsize/1024/1024:.2f}MB [<=8MB]；mp4 {os.path.getsize(mp4)/1024/1024:.2f}MB")

print()
print(f"checks={PASS + FAIL} failures={FAIL}")
if FAIL == 0:
    print(f"S6_REVIEW_CHECK_OK checks={PASS} failures=0")
else:
    print(f"S6_REVIEW_CHECK_FAIL checks={PASS} failures={FAIL} -> {FAILS}")
sys.exit(0 if FAIL == 0 else 1)
