#!/usr/bin/env python3
"""S5 QA 独立像素验收（T-20261220-001 · game-qa-lead）。

对 tools 无关的 QA 自拍 `shots/qa_*.png`（qa_screenshot.gd 产出，真实 GPU SubViewport 1280×720）
做 S3a brief 关键阈值复验，并派生 25% / 灰阶 / 纯黑剪影 / 4× 局部。
日志 `S5_qa_shots_output.txt` 用于数值一致性（QA_RESULT_LOG == QA_RESULT_B2）。
用法：python3 godot-extraction-raid/docs/team/v0.1.0/qa_check_shots.py
末行：QA_SHOTS_CHECK_OK checks=K failures=F
"""
import os
import re
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
LOG = os.path.join(HERE, "S5_qa_shots_output.txt")

CORAL = np.array([255, 107, 94])

checks = []


def load(name):
    return np.asarray(Image.open(os.path.join(SHOTS, name)).convert("RGB")).astype(int)


def check(cid, cond, value):
    ok = bool(cond)
    checks.append((cid, ok, value))
    print("%s %-28s %s" % ("PASS" if ok else "FAIL", cid, value))


def is_mint(arr, gmin=150, gr=60):
    return (arr[..., 1] >= gmin) & (arr[..., 1] - arr[..., 0] >= gr)


def is_coral(arr, rmin=150, rg=60):
    return (arr[..., 0] >= rmin) & (arr[..., 0] - arr[..., 1] >= rg)


def read_log():
    out = {}
    if not os.path.exists(LOG):
        return out
    for line in open(LOG, encoding="utf-8", errors="ignore"):
        m = re.match(r"^(QA_[A-Z0-9_]+)=(.*)$", line.strip())
        if m:
            out[m.group(1)] = m.group(2)
    return out


def derive():
    im = Image.open(os.path.join(SHOTS, "qa_01_block_hud_1280x720.png")).convert("RGB")
    im.resize((320, 180), Image.LANCZOS).save(os.path.join(SHOTS, "qa_01_block_hud_25pct.png"))
    im.convert("L").save(os.path.join(SHOTS, "qa_01_block_hud_grayscale.png"))
    g = np.asarray(im.convert("L")).astype(int)
    sil = np.where(g > 120, 0, 255).astype(np.uint8)
    Image.fromarray(sil, "L").save(os.path.join(SHOTS, "qa_01_block_hud_silhouette.png"))
    im4 = Image.open(os.path.join(SHOTS, "qa_02_block_backpack_1280x720.png")).convert("RGB")
    im4.crop((270, 162, 520, 330)).resize((1000, 672), Image.NEAREST).save(
        os.path.join(SHOTS, "qa_02_block_backpack_4x.png"))
    imr = Image.open(os.path.join(SHOTS, "qa_04_result_success_ledger_1280x720.png")).convert("RGB")
    imr.resize((320, 180), Image.LANCZOS).save(os.path.join(SHOTS, "qa_04_result_success_ledger_25pct.png"))
    print("DERIVED qa_01*_25pct/grayscale/silhouette qa_02_*_4x qa_04_*_25pct")


def main():
    derive()
    log = read_log()
    names = ["qa_01_block_hud_1280x720.png", "qa_02_block_backpack_1280x720.png",
             "qa_03_destroy_backpack_1280x720.png", "qa_04_result_success_ledger_1280x720.png",
             "qa_05_block_hud_after16_1280x720.png"]
    dims_ok = True
    for n in names:
        im = Image.open(os.path.join(SHOTS, n))
        if im.size != (1280, 720):
            dims_ok = False
        print("INFO %s %s %dx%d" % (n, im.size, im.size[0], im.size[1]))
    check("Q0_dimensions", dims_ok, "5 张 qa_*.png 均 1280x720")

    hud = load(names[0])
    hud16 = load(names[4])
    bp = load(names[1])
    des = load(names[2])
    succ = load(names[3])

    # Q1-Q4：交火 HUD（V1/V11/V2 口径）
    cell = hud[576:579, 40:43].reshape(-1, 3).mean(0)
    check("Q1_hud_hit_cell", cell[1] >= 180 and cell[1] - cell[0] >= 80,
          "(41,577) 3x3 mean RGB=(%.0f,%.0f,%.0f) G=%.0f G-R=%.0f [>=180,>=80]" % (cell[0], cell[1], cell[2], cell[1], cell[1] - cell[0]))
    preg = hud[301:421, 518:698]
    mint_world = int(((preg[..., 1] - preg[..., 0] >= 50) & (preg[..., 1] >= 110)).sum())
    check("Q2_world_mint_px", mint_world >= 250, "player+-90x60 MINT px=%d [>=250]" % mint_world)
    band = hud[0:22, :, :]
    coral_edge = int(((band[..., 0] >= 150) & (band[..., 0] - band[..., 1] >= 100)).sum())
    check("Q3_red_edge_zero", coral_edge == 0, "red band (0,0,1280,22) CORAL px=%d [=0]" % coral_edge)
    toast_mint = int(is_mint(hud[566:610, 24:342]).sum())
    check("Q4_toast_present", toast_mint >= 150, "toast (24,566,318,44) MINT px=%d [>=150]" % toast_mint)
    cell2 = hud16[576:579, 40:43].reshape(-1, 3).mean(0)
    check("Q5_after16_toast_gone", cell2[1] - cell2[0] < 40,
          "(41,577) after 1.6s RGB=(%.0f,%.0f,%.0f) G-R=%.0f [<40]" % (cell2[0], cell2[1], cell2[2], cell2[1] - cell2[0]))

    # Q6-Q9：背包命中态（V3/V12 口径）
    top = bp[174:177, 350:357].reshape(-1, 3).mean(0)
    check("Q6_backpack_top_edge", top[1] >= 180 and top[1] - top[0] >= 80,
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
    check("Q7_backpack_border_width", 2 <= run <= 4, "x=353 contiguous MINT rows from y=170: %d [3+-1]" % run)
    hfill = int(bp[184, 292, 1] - bp[184, 292, 0])
    ofill = int(bp[184, 366, 1] - bp[184, 366, 0])
    check("Q8_backpack_hit_fill", hfill >= 45, "(292,184) G-R=%d [>=45]" % hfill)
    check("Q9_backpack_other_cell", 25 <= ofill <= 44, "(366,184) G-R=%d [25..44]" % ofill)

    # Q10-Q11：损毁（V6 口径）
    zone = des[174:242, 282:424]
    z_coral = int(is_coral(zone, rmin=150, rg=60).sum())
    check("Q10_destroy_coral", z_coral >= 400, "(282..424,174..242) CORAL px=%d [>=400]" % z_coral)
    fbz = des[588:611, 282:703]
    fb_coral = int(is_coral(fbz, rmin=150, rg=60).sum())
    check("Q11_destroy_text", fb_coral >= 100, "feedback row (282..702,588..610) CORAL px=%d [>=100]" % fb_coral)

    # Q12：结算账本（V7 口径）
    bandz = succ[496:556, 250:662]
    mint_band = int(is_mint(bandz).sum())
    coral_band = int(is_coral(bandz).sum())
    check("Q12_ledger_mint_coral", mint_band >= 150 and coral_band >= 60,
          "ledger band (250..662,496..556) MINT px=%d [>=150] CORAL px=%d [>=60]" % (mint_band, coral_band))

    # Q13：账本数值一致性（日志）
    if log:
        l = log.get("QA_RESULT_LOG", "")
        r = log.get("QA_RESULT_B2", "")
        b2 = {}
        try:
            import json
            b2 = json.loads(r) if r else {}
        except Exception:
            b2 = {}
        check("Q13_ledger_numbers", l == r and int(b2.get("blocked", -1)) == 3 and len(b2.get("destroyed", [])) == 2,
              "QA_RESULT_LOG == QA_RESULT_B2 == %s" % (r or "<missing>"))
    else:
        check("Q13_ledger_numbers", False, "缺少 S5_qa_shots_output.txt")

    fails = [c for c in checks if not c[1]]
    print("checks=%d failures=%d" % (len(checks), len(fails)))
    if not fails:
        print("QA_SHOTS_CHECK_OK checks=%d failures=0" % len(checks))
        return 0
    print("QA_SHOTS_CHECK_FAIL: " + ", ".join(c[0] for c in fails))
    return 1


if __name__ == "__main__":
    sys.exit(main())
