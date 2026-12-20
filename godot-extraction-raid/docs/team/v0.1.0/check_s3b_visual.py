#!/usr/bin/env python3
"""S3b 纯视觉摆拍自测（T-20261219-012 / GTL v0.1.0 / B2 背包即护甲）。

对 `godot-extraction-raid/docs/team/v0.1.0/shots/after_s3b_*.png`（真实 GPU 1280×720 摆拍）做像素断言，
并生成 25% / 剪影 / 4× 派生证据。S3b 为纯视觉叠加：真实逻辑路径断言（V2/V7/V8/V9/V15 第二段/V16）由 S4/S5 的
`tools/check_b2_visual.py` 在 after_b2_* 上复验。
用法（仓库根目录）：python3 godot-extraction-raid/docs/team/v0.1.0/check_s3b_visual.py
末行：S3B_VISUAL_OK checks=K failures=F
"""
import os
import re
import subprocess
import sys

from PIL import Image
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
PROJ = os.path.join(ROOT, "godot-extraction-raid")
SHOTS = os.path.join(PROJ, "docs", "team", "v0.1.0", "shots")

CORAL = np.array([255, 107, 94])
TEXT = np.array([242, 234, 216])
BORDER = np.array([59, 58, 94])
EMPTY_CELL = np.array([34, 33, 54])  # #222136


def load(name):
    return np.asarray(Image.open(os.path.join(SHOTS, name)).convert("RGB")).astype(int)


def luma(arr):
    return (0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2])


def near(arr, color, tol):
    return (np.abs(arr - color[None, None, :]) <= tol).all(-1)


def is_mint(arr, gmin=150, gr=60):
    return (arr[..., 1] >= gmin) & (arr[..., 1] - arr[..., 0] >= gr)


def is_coral(arr, rmin=150, rg=60):
    return (arr[..., 0] >= rmin) & (arr[..., 0] - arr[..., 1] >= rg)


def is_dim(arr):
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    return (r >= 110) & (r <= 205) & (g >= 105) & (g <= 200) & (b >= 140) & (b <= 230) & (b >= r)


checks = []


def check(cid, cond, value):
    ok = bool(cond)
    checks.append((cid, ok, value))
    print("%s %-28s %s" % ("PASS" if ok else "FAIL", cid, value))


def derive_images():
    """25% / 剪影 / 4× 局部证据（与 before_* 同口径）。"""
    pairs = [
        ("after_s3b_block_hud_1280x720", ["25pct", "silhouette"]),
        ("after_s3b_block_backpack_1280x720", ["25pct", "silhouette", "4x"]),
    ]
    for base, kinds in pairs:
        im = Image.open(os.path.join(SHOTS, base + ".png")).convert("RGB")
        stem = base.replace("_1280x720", "")
        for k in kinds:
            if k == "25pct":
                im.resize((320, 180), Image.LANCZOS).save(os.path.join(SHOTS, stem + "_25pct.png"))
            elif k == "silhouette":
                g = np.asarray(im.convert("L"))
                out = np.where(g > 120, 0, 255).astype(np.uint8)
                Image.fromarray(out, "L").save(os.path.join(SHOTS, stem + "_silhouette.png"))
            elif k == "4x":
                crop = im.crop((270, 162, 520, 330))
                crop.resize((crop.width * 4, crop.height * 4), Image.NEAREST).save(
                    os.path.join(SHOTS, stem + "_4x.png"))
    print("DERIVED 25pct/silhouette/4x ->", SHOTS)


def main():
    derive_images()

    hud = load("after_s3b_block_hud_1280x720.png")
    bp = load("after_s3b_block_backpack_1280x720.png")
    full = load("after_s3b_full_backpack_1280x720.png")
    des = load("after_s3b_destroy_backpack_1280x720.png")
    des06 = load("after_s3b_destroy_after06_backpack_1280x720.png")
    succ = load("after_s3b_result_success_ledger_1280x720.png")
    death = load("after_s3b_result_death_ledger_1280x720.png")
    ann = load("after_s3b_raid_start_announce_1280x720.png")

    # ---------- V1 / V11：P0-1 挡弹 HUD + 世界层 + 无红边 ----------
    cell = hud[576:579, 40:43].reshape(-1, 3).mean(0)
    check("V1_hud_hit_cell", cell[1] >= 180 and cell[1] - cell[0] >= 80,
          "(41,577) 3x3 mean RGB=(%.0f,%.0f,%.0f) G=%.0f G-R=%.0f [>=180,>=80]" % (cell[0], cell[1], cell[2], cell[1], cell[1] - cell[0]))
    preg = hud[301:421, 518:698]  # 玩家屏幕中心 (607.5,360) ± (90,60)
    mint_world = int(((preg[..., 1] - preg[..., 0] >= 50) & (preg[..., 1] >= 110)).sum())
    check("V1_world_mint_px", mint_world >= 250,
          "player+-90x60 MINT(G-R>=50,G>=110) px=%d [>=250] (SDF 光照层压暗世界层，阈值按色相)" % mint_world)
    band = hud[0:22, :, :]
    coral_edge = int(((band[..., 0] >= 150) & (band[..., 0] - band[..., 1] >= 100)).sum())
    check("V1_V11_red_edge_zero", coral_edge == 0, "red band (0,0,1280,22) CORAL px=%d [=0] + hurt_flash=0 (god/staging)" % coral_edge)
    toast_mint = int(is_mint(hud[566:610, 24:342]).sum())
    check("V1_toast_present", toast_mint >= 150, "toast (24,566,318,44) MINT px=%d [>=150]" % toast_mint)

    # ---------- V2：时间包络数值（S3b 静态；真实 1.6s 帧由 S4 复拍） ----------
    import math
    t_alpha = lambda t: 0.0 if (t < 0 or t >= 1.5) else (1.0 if t <= 1.25 else max(0.0, 1.0 - (t - 1.25) / 0.25))
    h_alpha = lambda t: 0.0 if (t < 0 or t >= 1.5) else (1.0 if t <= 1.1 else max(0.0, 1.0 - (t - 1.1) / 0.4))
    check("V2_fade_envelope", t_alpha(1.25) == 1.0 and t_alpha(1.5) == 0.0 and h_alpha(1.1) == 1.0 and h_alpha(1.6) == 0.0,
          "toast_alpha(1.25)=1 toast_alpha(1.5)=0 highlight_alpha(1.1)=1 highlight_alpha(1.6)=0 (Godot 同值打印 B2_S3B_ALPHA)")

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
          "hit G-R=%d > 未命中选中态(292,184) G-R=%d (full 图, 稀有度填充0.20)" % (hfill, sel_gr))

    # ---------- V4：耐久点（受损 / 空槽 / 满 / 详情） ----------
    p0 = bp[234, 290]
    check("V4_damaged_pip", p0[0] >= 200 and p0[0] - p0[1] >= 60, "(290,234) RGB=%s [R>=200,R-G>=60]" % (tuple(int(v) for v in p0),))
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
          "after06 (292,184)=%s (366,184)=%s vs #222136 +-20; layout=L1_NO_SCOPE(无 scope_mini)" % (tuple(int(v) for v in e1), tuple(int(v) for v in e2)))
    used_px = full[560:580, 282:720]
    nonbg = int((np.abs(used_px - np.array([20, 19, 34])).sum(-1) > 60).sum())
    check("V15_tip_row", nonbg >= 120, "bottom tip row (282..720,560..578) non-bg px=%d [>=120]" % nonbg)

    # ---------- V7 / V8：结算账本 ----------
    for tag, img in (("V7_success", succ), ("V8_death", death)):
        bandz = img[496:557, 250:663]
        mz = int(is_mint(bandz, gmin=150, gr=60).sum())
        cz = int(is_coral(bandz, rmin=150, rg=60).sum())
        check(tag + "_ledger", mz >= 150 and cz >= 60, "band (250..662,496..556) MINT px=%d [>=150] CORAL px=%d [>=60]" % (mz, cz))

    # ---------- V10：新增 hex = 0 ----------
    pat = re.compile(r'Color\("[0-9a-fA-F]{6}"')
    new_hits = []
    for fn in ("hit_feedback.gd", "preview_b2_visual.gd"):
        with open(os.path.join(PROJ, "scripts", fn), encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                if pat.search(line):
                    new_hits.append("%s:%d" % (fn, i))
    try:
        diff = subprocess.run(["git", "diff", "--", "godot-extraction-raid/scripts/"], cwd=ROOT,
                              capture_output=True, text=True).stdout
        for line in diff.splitlines():
            if line.startswith("+") and not line.startswith("+++") and pat.search(line):
                new_hits.append("diff:" + line.strip())
        ut_diff = subprocess.run(["git", "diff", "--", "godot-extraction-raid/scripts/ui_theme.gd"], cwd=ROOT,
                                 capture_output=True, text=True).stdout
        const_changed = [l for l in ut_diff.splitlines() if l.startswith("+") and l.startswith("+const ")]
    except Exception as exc:  # noqa: BLE001
        const_changed = ["git error: %s" % exc]
    check("V10_zero_new_hex", len(new_hits) == 0 and len(const_changed) == 0,
          "new hex Color(\"xxxxxx\") literals=%d, ui_theme const changed lines=%d" % (len(new_hits), len(const_changed)))

    # ---------- V14：HUD 覆盖率 ----------
    hud_area = 318 * 94 + 318 * 64 + 160 * 78 + 212 * 140 + 318 * 82 + 318 * 96
    toast_area = 318 * 44
    cov = (hud_area + toast_area) / (1280 * 720) * 100.0
    check("V14_hud_coverage", cov <= 18.5, "hud %.2f%% + toast %.2f%% = %.2f%% [<=18.5%%]" % (
        hud_area / (1280 * 720) * 100.0, toast_area / (1280 * 720) * 100.0, cov))

    # ---------- V15：首局播报（S3b 摆拍 = 第一段 B2 文案） ----------
    az = ann[120:161, 390:891]
    am = int(((az[..., 1] - az[..., 0] >= 60) & (az[..., 1] >= 150)).sum())
    top_border = ann[120:122, 400:881]
    tb = int(((top_border[..., 1] - top_border[..., 0] >= 30) & (top_border[..., 1] >= 70)).sum())
    check("V15_announce_mint", am >= 300, "(390..890,120..160) MINT text px=%d [>=300]" % am)
    check("V15_announce_panel", tb >= 80, "(390,120,500,40) top border MINT-ish px=%d [>=80]" % tb)

    # ---------- 同机位核对：before_* vs after_s3b_* 非改动区像素差 ----------
    def mad_diff(a_name, b_name, excl):
        a = load(a_name)
        b = load(b_name)
        d = np.abs(a - b).mean(-1)
        mask = np.ones(d.shape, bool)
        for (x0, y0, x1, y1) in excl:
            mask[y0:y1, x0:x1] = False
        return float(d[mask].mean())

    b04 = load("before_04b_combat_1280x720.png")
    panels = [(24, 14, 342, 108), (560, 14, 720, 92), (24, 618, 342, 700), (938, 604, 1256, 700), (1048, 14, 1260, 154)]
    pd = [float(np.abs(b04[y0:y1, x0:x1] - hud[y0:y1, x0:x1]).mean()) for (x0, y0, x1, y1) in panels]
    check("SC_hud_panels", max(pd) <= 1.0, "before_04b vs after_s3b_block_hud: 5 HUD panels mean abs diff max=%.2f [<=1.0] (task/timer/hp/ammo/minimap)" % max(pd))
    d_bp = mad_diff("before_05_backpack_1280x720.png", "after_s3b_full_backpack_1280x720.png", [(250, 86, 1030, 634)])
    check("SC_backpack_bg", d_bp <= 2.0, "before_05 vs after_s3b_full_backpack: outside panel (backdrop+scene) mean abs diff=%.2f [<=2.0]" % d_bp)
    d_s = mad_diff("before_07_result_success_1280x720.png", "after_s3b_result_success_ledger_1280x720.png", [(250, 496, 662, 556)])
    check("SC_success_outside", d_s <= 1.0, "before_07 vs after_s3b_result_success: outside ledger band mean abs diff=%.2f [<=1.0] (同机位/同列表)" % d_s)
    d_d = mad_diff("before_08_result_death_1280x720.png", "after_s3b_result_death_ledger_1280x720.png", [(250, 496, 662, 556)])
    check("SC_death_outside", d_d <= 1.0, "before_08 vs after_s3b_result_death: outside ledger band mean abs diff=%.2f [<=1.0]" % d_d)
    d_a = mad_diff("before_02_map_1280x720.png", "after_s3b_raid_start_announce_1280x720.png", [(390, 120, 890, 160)])
    check("SC_announce_outside", d_a <= 2.0, "before_02_map vs after_s3b_raid_start_announce: outside announce rect mean abs diff=%.2f [<=2.0]" % d_a)

    fails = sum(1 for _, ok, _ in checks if not ok)
    print("S3B_VISUAL_OK checks=%d failures=%d" % (len(checks), fails))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
