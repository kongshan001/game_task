#!/usr/bin/env python3
"""B2「背包即护甲」真实逻辑路径视觉自测（T-20261219-013 / GTL v0.1.0 / S4）。

对 `tools/screenshot_b2.gd` 产出的 `docs/team/v0.1.0/shots/after_b2_*.png` 做像素断言（S3a brief V1–V17），
并派生 `after_b2_block_backpack_4x.png`。日志（`S4_shots_output.txt`，screenshot_b2.gd 原始 stdout）用于
数值一致性核对（账本 == block log 等）；`docs/perf.json` 用于 V13。
用法（仓库根目录）：python3 godot-extraction-raid/tools/check_b2_visual.py
末行：B2_VISUAL_OK checks=K failures=F
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROJ = os.path.join(ROOT, "godot-extraction-raid")
SHOTS = os.path.join(PROJ, "docs", "team", "v0.1.0", "shots")
LOG = os.path.join(PROJ, "docs", "team", "v0.1.0", "S4_shots_output.txt")

CORAL = np.array([255, 107, 94])
TEXT = np.array([242, 234, 216])
BORDER = np.array([59, 58, 94])
EMPTY_CELL = np.array([34, 33, 54])  # #222136

checks = []


def load(name):
    return np.asarray(Image.open(os.path.join(SHOTS, name)).convert("RGB")).astype(int)


def luma(arr):
    return 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]


def near(arr, color, tol):
    return (np.abs(arr - color[None, None, :]) <= tol).all(-1)


def is_mint(arr, gmin=150, gr=60):
    return (arr[..., 1] >= gmin) & (arr[..., 1] - arr[..., 0] >= gr)


def is_coral(arr, rmin=150, rg=60):
    return (arr[..., 0] >= rmin) & (arr[..., 0] - arr[..., 1] >= rg)


def is_dim(arr):
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    return (r >= 110) & (r <= 205) & (g >= 105) & (g <= 200) & (b >= 140) & (b <= 230) & (b >= r)


def check(cid, cond, value):
    ok = bool(cond)
    checks.append((cid, ok, value))
    print("%s %-30s %s" % ("PASS" if ok else "FAIL", cid, value))


def read_log():
    if not os.path.exists(LOG):
        return {}
    out = {}
    with open(LOG, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("B2_") and "=" in line:
                k, v = line.split("=", 1)
                out.setdefault(k, v)
    return out


def derive_4x():
    im = Image.open(os.path.join(SHOTS, "after_b2_block_backpack_1280x720.png")).convert("RGB")
    crop = im.crop((270, 162, 520, 330))
    crop.resize((crop.width * 4, crop.height * 4), Image.NEAREST).save(
        os.path.join(SHOTS, "after_b2_block_backpack_4x.png"))
    print("DERIVED after_b2_block_backpack_4x.png")


def baseline_hexes():
    pat = re.compile(r'Color\("[0-9a-fA-F]{6}"')
    found = set()
    ls = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD", "godot-extraction-raid/scripts/"],
                        cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    for path in ls:
        if not path.endswith(".gd"):
            continue
        blob = subprocess.run(["git", "show", "HEAD:" + path], cwd=ROOT, capture_output=True, text=True).stdout
        for m in pat.findall(blob):
            found.add(m)
    return found, pat


def main():
    derive_4x()
    log = read_log()

    hud = load("after_b2_block_hud_1280x720.png")
    hud16 = load("after_b2_block_hud_after16_1280x720.png")
    bp = load("after_b2_block_backpack_1280x720.png")
    full = load("after_b2_full_backpack_1280x720.png")
    des = load("after_b2_destroy_backpack_1280x720.png")
    des06 = load("after_b2_destroy_after06_backpack_1280x720.png")
    succ = load("after_b2_result_success_ledger_1280x720.png")
    succf = load("after_b2_result_success_ledger_01s_1280x720.png")
    death = load("after_b2_result_death_ledger_1280x720.png")
    seven = load("after_b2_result_7items_1280x720.png")
    ann = load("after_b2_raid_start_announce_1280x720.png")
    ann32 = load("after_b2_raid_start_announce_32_1280x720.png")

    # ---------- V1 / V11：挡弹 HUD + 世界层 + 无红边 ----------
    cell = hud[576:579, 40:43].reshape(-1, 3).mean(0)
    check("V1_hud_hit_cell", cell[1] >= 180 and cell[1] - cell[0] >= 80,
          "(41,577) 3x3 mean RGB=(%.0f,%.0f,%.0f) G=%.0f G-R=%.0f [>=180,>=80]" % (cell[0], cell[1], cell[2], cell[1], cell[1] - cell[0]))
    preg = hud[301:421, 518:698]
    mint_world = int(((preg[..., 1] - preg[..., 0] >= 50) & (preg[..., 1] >= 110)).sum())
    check("V1_world_mint_px", mint_world >= 250,
          "player+-90x60 MINT(G-R>=50,G>=110) px=%d [>=250] (SDF 光照压暗世界层，按色相口径)" % mint_world)
    band = hud[0:22, :, :]
    coral_edge = int(((band[..., 0] >= 150) & (band[..., 0] - band[..., 1] >= 100)).sum())
    check("V1_V11_red_edge_zero", coral_edge == 0, "red band (0,0,1280,22) CORAL px=%d [=0]" % coral_edge)
    toast_mint = int(is_mint(hud[566:610, 24:342]).sum())
    check("V1_toast_present", toast_mint >= 150, "toast (24,566,318,44) MINT px=%d [>=150]" % toast_mint)

    # ---------- V2：1.6s 后 toast 消失 ----------
    cell2 = hud16[576:579, 40:43].reshape(-1, 3).mean(0)
    check("V2_after16_toast_gone", cell2[1] - cell2[0] < 40,
          "(41,577) after 1.6s RGB=(%.0f,%.0f,%.0f) G-R=%.0f [<40]" % (cell2[0], cell2[1], cell2[2], cell2[1] - cell2[0]))

    # ---------- V3 / V12：背包命中边 3px + 命中格最亮 + 其余占格 ----------
    top = bp[174:177, 350:357].reshape(-1, 3).mean(0)
    check("V3_top_edge", top[1] >= 180 and top[1] - top[0] >= 80,
          "top edge (350..356,174..176) mean RGB=(%.0f,%.0f,%.0f) G-R=%.0f [>=180,>=80]" % (top[0], top[1], top[2], top[1] - top[0]))
    run = 0
    started = False
    for y in range(170, 181):
        px = bp[y, 353]
        m = px[1] >= 150 and px[1] - px[0] >= 80
        if m:
            started = True
            run += 1
        elif started:
            break
    check("V3_V12_border_width", 2 <= run <= 4, "x=353 contiguous MINT rows from y=170: %d [3+-1]" % run)
    hfill = int(bp[184, 292, 1] - bp[184, 292, 0])
    ofill = int(bp[184, 366, 1] - bp[184, 366, 0])
    check("V3_hit_fill", hfill >= 45, "(292,184) RGB=%s G-R=%d [>=45]" % (tuple(int(v) for v in bp[184, 292]), hfill))
    check("V3_other_cell", 25 <= ofill <= 44, "(366,184) RGB=%s G-R=%d [25..44]" % (tuple(int(v) for v in bp[184, 366]), ofill))
    sel_gr = int(full[184, 292, 1] - full[184, 292, 0])
    check("V12_hit_gt_selected", hfill >= 45 and hfill > sel_gr,
          "hit G-R=%d > 未命中选中态(292,184) G-R=%d (full 图)" % (hfill, sel_gr))

    # ---------- V4：耐久点 ----------
    p0 = bp[234, 290]
    check("V4_damaged_pip", p0[0] >= 200 and p0[0] - p0[1] >= 60,
          "(290,234) RGB=%s [R>=200,R-G>=60]" % (tuple(int(v) for v in p0),))
    p1 = bp[234, 296]
    check("V4_empty_slot", bool(near(p1[None, :], BORDER, 20)[0]), "(296,234) RGB=%s vs #3b3a5e +-20" % (tuple(int(v) for v in p1),))
    f0, f1 = full[234, 290], full[234, 296]
    check("V4_full_pips", bool(near(f0[None, :], TEXT, 20)[0] and near(f1[None, :], TEXT, 20)[0]),
          "full (290,234)=%s (296,234)=%s vs #f2ead8 +-20" % (tuple(int(v) for v in f0), tuple(int(v) for v in f1)))
    det = bp[290:301, 976:999]
    det_coral = int(is_coral(det, rmin=150, rg=60).sum())
    check("V4_detail_coral", det_coral >= 20, "detail pips (976..998,290..300) CORAL px=%d [>=20]" % det_coral)

    # ---------- V5：半区字标 + 分隔线 ----------
    fl = int(is_dim(full[198:218, 256:276]).sum())
    bl = int(is_dim(full[346:366, 256:276]).sum())
    check("V5_front_label", fl >= 10, "(256,198,20,20) DIM px=%d [>=10]" % fl)
    check("V5_back_label", bl >= 10, "(256,346,20,20) DIM px=%d [>=10]" % bl)
    l319 = float(luma(full[319, 282:721]).mean())
    l316 = float(luma(full[316, 282:721]).mean())
    check("V5_sep_line", l319 - l316 >= 8.0, "luma row319=%.1f row316=%.1f diff=+%.1f [>=8]" % (l319, l316, l319 - l316))

    # ---------- V6：损毁碎裂 → 0.6s 后格空 ----------
    zone = des[174:242, 282:424]
    z_coral = int(is_coral(zone, rmin=150, rg=60).sum())
    check("V6_destroy_coral", z_coral >= 400, "(282..424,174..242) CORAL px=%d [>=400] (t=0.15s)" % z_coral)
    fbz = des[588:611, 282:703]
    fb_coral = int(is_coral(fbz, rmin=150, rg=60).sum())
    check("V6_destroy_text", fb_coral >= 100, "feedback row (282..702,588..610) CORAL px=%d [>=100]" % fb_coral)
    e1, e2 = des06[184, 292], des06[184, 366]
    check("V6_after06_empty", bool(near(e1[None, :], EMPTY_CELL, 20)[0] and near(e2[None, :], EMPTY_CELL, 20)[0]),
          "after06 (292,184)=%s (366,184)=%s vs #222136 +-20" % (tuple(int(v) for v in e1), tuple(int(v) for v in e2)))
    if log:
        ids = log.get("B2_DESTROY_LAYOUT_IDS", "")
        check("V6_layout_no_scope", "scope_mini" not in ids.split(","), "B2_DESTROY_LAYOUT_IDS=%s [无 scope_mini]" % ids)
    else:
        check("V6_layout_no_scope", False, "S4_shots_output.txt 缺失（跑 tools/screenshot_b2.gd 并保存 stdout）")

    # ---------- V7 / V8：结算账本 + 数值一致 ----------
    for tag, img in (("V7_success", succ), ("V8_death", death)):
        bandz = img[496:557, 250:663]
        mz = int(is_mint(bandz, gmin=150, gr=60).sum())
        cz = int(is_coral(bandz, rmin=150, rg=60).sum())
        check(tag + "_ledger", mz >= 150 and cz >= 60, "band (250..662,496..556) MINT px=%d [>=150] CORAL px=%d [>=60]" % (mz, cz))
    try:
        sl = json.loads(log.get("B2_SUCCESS_LOG", "{}"))
        sr = json.loads(log.get("B2_SUCCESS_RESULT_B2", "{}"))
        check("V7_success_numbers", sl == sr and int(sl.get("blocked", -1)) == 3 and len(sl.get("destroyed", [])) == 2,
              "B2_SUCCESS_LOG == RESULT_B2 == %s" % json.dumps(sl, ensure_ascii=False))
        dl = json.loads(log.get("B2_DEATH_LOG", "{}"))
        dr = json.loads(log.get("B2_DEATH_RESULT_B2", "{}"))
        check("V8_death_numbers", dl == dr and int(dl.get("blocked", -1)) == 3 and len(dl.get("destroyed", [])) == 1,
              "B2_DEATH_LOG == RESULT_B2 == %s" % json.dumps(dl, ensure_ascii=False))
    except Exception as exc:  # noqa: BLE001
        check("V7_success_numbers", False, "log parse error: %s" % exc)
        check("V8_death_numbers", False, "log parse error: %s" % exc)

    # ---------- V9：7 件物资 → 6 行 + 「另有 1 项」 ----------
    hdr_dim = int(is_dim(seven[230:254, 480:662]).sum())
    check("V9_header_extra", hdr_dim >= 40, "表头右侧 (480..662,230..254) DIM px=%d [>=40] 「另有 1 项」" % hdr_dim)
    row_band = float(luma(seven[490:496, 250:662]).mean())
    ledger_fill = float(np.median(luma(seven[496:556, 250:662])))
    check("V9_no_7th_row", abs(row_band - ledger_fill) <= 6.0,
          "y490..496 mean luma=%.1f vs ledger fill(median)=%.1f diff=%.1f [<=6/255]" % (row_band, ledger_fill, abs(row_band - ledger_fill)))

    # ---------- V10：新增 hex = 0（新增字面量必须属于基线既有 hex） ----------
    try:
        whitelist, pat = baseline_hexes()
        new_hits = []
        diff = subprocess.run(["git", "diff", "HEAD", "--", "godot-extraction-raid/scripts/"], cwd=ROOT,
                              capture_output=True, text=True).stdout
        for line in diff.splitlines():
            if line.startswith("+") and not line.startswith("+++"):
                for m in pat.findall(line):
                    if m not in whitelist:
                        new_hits.append(line.strip())
        # 未跟踪的新文件也扫
        for fn in ("backpack_armor.gd",):
            p = os.path.join(PROJ, "scripts", fn)
            if os.path.exists(p):
                with open(p, encoding="utf-8") as fh:
                    for i, line in enumerate(fh, 1):
                        for m in pat.findall(line):
                            if m not in whitelist:
                                new_hits.append("%s:%d %s" % (fn, i, line.strip()))
        ut_diff = subprocess.run(["git", "diff", "HEAD", "--", "godot-extraction-raid/scripts/ui_theme.gd"], cwd=ROOT,
                                 capture_output=True, text=True).stdout
        const_changed = [l for l in ut_diff.splitlines() if l.startswith("+") and l.startswith("+const ")]
        check("V10_zero_new_hex", len(new_hits) == 0 and len(const_changed) == 0,
              "new hex literals=%d, ui_theme const changed=%d (whitelist=%d baseline hexes)" % (len(new_hits), len(const_changed), len(whitelist)))
    except Exception as exc:  # noqa: BLE001
        check("V10_zero_new_hex", False, "git error: %s" % exc)

    # ---------- V11（逻辑）/ V16（背包闪白）----------
    try:
        lh = json.loads(log.get("B2_HUD_LAST_HIT", "{}"))
        check("V11_last_hit_no_hurt", bool(lh.get("blocked", False)) and float(lh.get("hurt_flash", 1.0)) == 0.0,
              "last_hit blocked=%s hurt_flash=%s [=0]" % (lh.get("blocked"), lh.get("hurt_flash")))
    except Exception as exc:  # noqa: BLE001
        check("V11_last_hit_no_hurt", False, "log parse error: %s" % exc)
    nb = hud[345:375, 592:622]
    nw = int(((nb[..., 0] >= 200) & (nb[..., 1] >= 200) & (nb[..., 2] >= 200)).sum())
    check("V16_pack_flash_nearwhite", nw >= 20, "player 30x30 近白像素(R,G,B>=200)=%d [>=20] (before_04b 同区=8)" % nw)

    # ---------- V13：性能（docs/perf.json）----------
    try:
        with open(os.path.join(PROJ, "docs", "perf.json"), encoding="utf-8") as fh:
            perf = json.load(fh)
        ra = perf.get("raid", {})
        avg = float(ra.get("fps_avg", 0.0))
        p95 = float(ra.get("frame_ms_p95", 999.0))
        dcmax = int(perf.get("raid_draw_calls", {}).get("max", 999))
        nodes = int(perf.get("node_count", 999))
        ok = avg >= 45.9 and avg >= 30.0 and p95 <= 31.3 and p95 <= 33.333 and dcmax <= 280 and nodes <= 117
        check("V13_perf", ok, "avg=%.2f [>=45.9] p95=%.2fms [<=31.3] dc_max=%d [<=280] nodes=%d [<=117] loadavg=%s" % (
            avg, p95, dcmax, nodes, perf.get("loadavg", "?")))
    except Exception as exc:  # noqa: BLE001
        check("V13_perf", False, "perf.json error: %s" % exc)

    # ---------- V14：HUD 覆盖率 ----------
    hud_area = 318 * 94 + 318 * 64 + 160 * 78 + 212 * 140 + 318 * 82 + 318 * 96
    toast_area = 318 * 44
    cov = (hud_area + toast_area) / (1280 * 720) * 100.0
    check("V14_hud_coverage", cov <= 18.5, "hud %.2f%% + toast %.2f%% = %.2f%% [<=18.5%%]" % (
        hud_area / (1280 * 720) * 100.0, toast_area / (1280 * 720) * 100.0, cov))

    # ---------- V15：首局两段文案 ----------
    az = ann[120:161, 390:891]
    am = int(((az[..., 1] - az[..., 0] >= 60) & (az[..., 1] >= 150)).sum())
    check("V15_announce_mint", am >= 300, "(390..890,120..160) MINT text px=%d [>=300]" % am)
    top_border = ann[120:122, 400:881]
    tb = int(((top_border[..., 1] - top_border[..., 0] >= 30) & (top_border[..., 1] >= 70)).sum())
    check("V15_announce_panel", tb >= 80, "(390,120,500,40) top border MINT-ish px=%d [>=80]" % tb)
    az32 = ann32[120:161, 390:891]
    am32 = int(((az32[..., 1] - az32[..., 0] >= 60) & (az32[..., 1] >= 150)).sum())
    dd = float(np.abs(ann[120:160, 390:890] - ann32[120:160, 390:890]).mean())
    ok15 = am32 >= 300 and dd >= 3.0
    if log:
        ok15 = ok15 and log.get("B2_ANNOUNCE_2", "").startswith("行动开始") and "背包格会替你挡子弹" in log.get("B2_ANNOUNCE_1", "")
    check("V15_announce_second", ok15, "3.5s MINT px=%d [>=300]; diff vs 0.5s=%.1f [>=3]; text2=%s" % (
        am32, dd, log.get("B2_ANNOUNCE_2", "?")[:14]))

    # ---------- V17：账本淡入（_t≈0.06s → 20–40% 终值）----------
    gr_fade = float(np.clip(succf[496:556, 250:662, 1] - succf[496:556, 250:662, 0], 0, None).mean())
    gr_final = float(np.clip(succ[496:556, 250:662, 1] - succ[496:556, 250:662, 0], 0, None).mean())
    ratio = gr_fade / max(gr_final, 1e-6)
    ft = log.get("B2_LEDGER_FADE_T", "?")
    check("V17_ledger_fade", 0.20 <= ratio <= 0.40, "MINT 通道差均值 fade/final=%.3f [0.20..0.40]; _t=%s" % (ratio, ft))

    # ---------- 记录 before 对照（不参与 gate）----------
    b04 = load("before_04b_combat_1280x720.png")
    nwb = b04[345:375, 592:622]
    nwb_n = int(((nwb[..., 0] >= 200) & (nwb[..., 1] >= 200) & (nwb[..., 2] >= 200)).sum())
    print("INFO before_04b 同区域近白像素=%d（V16 对照，brief 写 0，实测 %d）" % (nwb_n, nwb_n))

    fails = sum(1 for _, ok, _ in checks if not ok)
    print("B2_VISUAL_OK checks=%d failures=%d" % (len(checks), fails))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
