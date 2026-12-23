#!/usr/bin/env python3
"""Build game-security-lab/index.html (single file, no CDN) from the rating trend SVG + inline data."""
from __future__ import annotations

from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SVG = (LAB / "rating" / "trend.svg").read_text(encoding="utf-8")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cloud Ranch 游戏安全红蓝实验室 · T-20261224-006</title>
<style>
:root{
  color-scheme: dark;
  --bg:#111311; --surface-1:#191c19; --surface-2:#222622; --surface-3:#2b302b;
  --border:#39403a; --text-primary:#ffffff; --text-secondary:#c3cabf; --text-muted:#96a094;
  --accent:#39a865; --accent-soft:#1b3b28; --good:#39c26b; --good-bg:#123020;
  --warn:#fab219; --warn-bg:#3a2f12; --bad:#e05a5a; --bad-bg:#3a1c1c; --blocked:#8b8b85;
  --mono: ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  --sans: -apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue",Arial,sans-serif;
}
html[data-theme="light"]{
  color-scheme: light;
  --bg:#f4f3ef; --surface-1:#fcfcfb; --surface-2:#f0efec; --surface-3:#e7e6e2;
  --border:#d8d6cf; --text-primary:#0b0b0b; --text-secondary:#3a3a36; --text-muted:#6b6a63;
  --accent:#1f7a46; --accent-soft:#dbf1e2; --good:#12833b; --good-bg:#dff3e6;
  --warn:#8a6200; --warn-bg:#fbf0cf; --bad:#b02a2a; --bad-bg:#f9dede; --blocked:#6d6c66;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text-primary);font-family:var(--sans);line-height:1.55;font-size:14px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
header.top{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--border)}
.top-inner{max-width:1320px;margin:0 auto;padding:10px 24px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.brand{font-weight:700;font-size:15px;letter-spacing:.2px}
.brand small{font-weight:500;color:var(--text-muted);margin-left:8px;font-size:12px}
nav.tabs{display:flex;gap:6px;flex-wrap:wrap;margin-left:auto}
.tab{background:transparent;border:1px solid var(--border);color:var(--text-secondary);padding:6px 12px;border-radius:999px;font-size:13px;cursor:pointer}
.tab:hover{border-color:var(--accent)}
.tab[aria-selected="true"]{background:var(--accent-soft);border-color:var(--accent);color:var(--text-primary);font-weight:600}
.icon-btn{background:var(--surface-2);border:1px solid var(--border);color:var(--text-secondary);border-radius:8px;padding:5px 9px;cursor:pointer;font-size:12px}
main{max-width:1320px;margin:0 auto;padding:22px 24px 70px}
section.panel{display:none}
section.panel.active{display:block}
.hero h1{font-size:29px;line-height:1.25;margin:0 0 8px}
.hero p.lead{color:var(--text-secondary);margin:0 0 14px;max-width:1100px;font-size:15px}
.badges{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0 16px}
.badge{border:1px solid var(--border);background:var(--surface-1);padding:5px 10px;border-radius:999px;font-size:12px;color:var(--text-secondary)}
.badge b{color:var(--text-primary)}
.badge.good{border-color:var(--good);background:var(--good-bg);color:var(--good)}
.badge.warn{border-color:var(--warn);background:var(--warn-bg);color:var(--warn)}
.stats{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin:14px 0 18px}
.stat{background:var(--surface-1);border:1px solid var(--border);border-radius:12px;padding:14px 14px 12px}
.stat .num{font-size:25px;font-weight:700;letter-spacing:-.5px}
.stat .lbl{font-size:12px;color:var(--text-muted);margin-top:2px}
.stat.good .num{color:var(--good)} .stat.warn .num{color:var(--warn)} .stat.bad .num{color:var(--bad)}
.card{background:var(--surface-1);border:1px solid var(--border);border-radius:12px;padding:16px 18px;margin-top:14px}
.card h2{font-size:16px;margin:0 0 10px}
.card h3{font-size:14px;margin:12px 0 6px}
ul.tight{margin:0;padding-left:18px}
ul.tight li{margin:5px 0;color:var(--text-secondary)}
ul.tight li b{color:var(--text-primary)}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--border);vertical-align:top}
th{color:var(--text-muted);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.4px}
tbody tr:nth-child(even){background:color-mix(in srgb,var(--surface-2) 45%,transparent)}
td.mono,code,pre{font-family:var(--mono)}
code{font-size:12px;background:var(--surface-2);padding:1px 5px;border-radius:4px}
pre{background:var(--surface-2);border:1px solid var(--border);border-radius:8px;padding:10px 12px;overflow:auto;font-size:12px;margin:8px 0}
.pill{display:inline-block;font-size:11px;padding:2px 8px;border-radius:999px;border:1px solid var(--border);white-space:nowrap;font-weight:600}
.pill.good{color:var(--good);background:var(--good-bg);border-color:var(--good)}
.pill.warn{color:var(--warn);background:var(--warn-bg);border-color:var(--warn)}
.pill.bad{color:var(--bad);background:var(--bad-bg);border-color:var(--bad)}
.pill.blocked{color:var(--blocked);background:var(--surface-2);border-color:var(--border)}
.chart-wrap{background:var(--surface-1);border:1px solid var(--border);border-radius:12px;padding:8px;margin-top:14px;overflow:hidden}
.chart-wrap svg{width:100%;height:auto;display:block}
.grid2{display:grid;grid-template-columns:1.1fr .9fr;gap:14px}
.round{border-left:4px solid var(--accent);padding-left:14px;margin:18px 0 6px}
.round h3{margin:0 0 4px;font-size:16px}
.round .meta{color:var(--text-muted);font-size:12.5px;margin-bottom:8px}
.center{text-align:center} .right{text-align:right} .nowrap{white-space:nowrap}
.muted{color:var(--text-muted)}
@media (max-width:900px){
  .stats{grid-template-columns:repeat(2,1fr)}
  .grid2{grid-template-columns:1fr}
  .hero h1{font-size:23px}
  .top-inner{padding:8px 14px} main{padding:16px 14px 60px}
  table{display:block;overflow-x:auto}
}
</style>
</head>
<body>
<header class="top">
  <div class="top-inner">
    <div class="brand">Cloud Ranch 游戏安全红蓝实验室 <small>game-security-lab · T-20261224-006</small></div>
    <nav class="tabs" id="tabs" role="tablist">
      <button class="tab" data-tab="overview" role="tab" aria-selected="true">总览</button>
      <button class="tab" data-tab="rounds" role="tab" aria-selected="false">轮次</button>
      <button class="tab" data-tab="redblue" role="tab" aria-selected="false">攻防对照</button>
      <button class="tab" data-tab="behavior" role="tab" aria-selected="false">AI 攻击行为</button>
      <button class="tab" data-tab="rating" role="tab" aria-selected="false">评级</button>
      <button class="tab" data-tab="compliance" role="tab" aria-selected="false">合规与局限</button>
    </nav>
    <button class="icon-btn" id="themeBtn" title="切换主题">◐ 主题</button>
  </div>
</header>
<main>
<!-- ==================== OVERVIEW ==================== -->
<section class="panel active" id="panel-overview">
  <div class="hero">
    <h1>自研游戏 Cloud Ranch × 开源攻击智能体：3 轮红蓝对抗，安全能力 0.0 (L1) → 100.0 (L5)</h1>
    <p class="lead">写了一个只绑 <code>127.0.0.1</code> 的放置点击游戏 <b>Cloud Ranch 云端牧场</b>（Python 标准库 + HTML/JS 客户端）：v0 故意植入 <b>8 类游戏外挂/破解弱点</b>；用 T-20261224-002 实测可跑的开源攻击工具（<b>Cairn 0.2.1 local</b>、<b>pentest-ai 1.6.3</b>）+ <b>游戏特化攻击脚本</b> 打 3 轮；蓝队按每条真实攻击路径逐条加固（服务端权威 → HMAC/nonce/时间窗 → 限速 → 审计/蜜签 → <b>3-strike 熔断封禁 + 违规进度清零（自毁）+ 诱饵假数据</b>）；每版用 <code>rate.py</code> 对运行中的 app 做真实 HTTP 重放打分。</p>
    <div class="badges">
      <span class="badge good">评分 <b>0.0 → 73.0 → 95.0 → 100.0</b>（L1 → L3 → L4 → L5）</span>
      <span class="badge">红队 3 轮 · 蓝队 4 版（ranch_v0..v3）</span>
      <span class="badge">回归 <b>19 + 12 + 10</b> 断言全过</span>
      <span class="badge warn">只打 127.0.0.1 自建靶场</span>
    </div>
    <div class="stats" id="heroStats">
      <div class="stat good"><div class="num">0.0 → 100.0</div><div class="lbl">安全能力评分（v0 → v3）</div></div>
      <div class="stat good"><div class="num">L1 → L5</div><div class="lbl">能力等级</div></div>
      <div class="stat"><div class="num">3 轮</div><div class="lbl">红蓝对抗（R1/R2/R3）</div></div>
      <div class="stat"><div class="num">8 类</div><div class="lbl">游戏作弊弱点目录（权重和 100）</div></div>
      <div class="stat"><div class="num">≈6,300</div><div class="lbl">AI 红队请求（Cairn 354+279 · ptai 5,137+493）</div></div>
      <div class="stat warn"><div class="num">4 + 10 + 8</div><div class="lbl">主动防御 / 卫生 / 弱点检查项</div></div>
    </div>
  </div>

  <div class="chart-wrap" id="trendChart"><!--TREND_SVG--></div>

  <div class="card">
    <h2>四条最值得记住的</h2>
    <ul class="tight">
      <li><b>1) 服务端权威是第一根因修复</b>：v0 的 8 类里 5 类（自报 amount、客户端时间、存档、排行榜、批量）根子都是「服务端相信客户端」。v1 把奖励/冷却/计分/存档全部收归服务端，分数 0 → 73。</li>
      <li><b>2) 签名挡不住脚本，只能把速率压回正常</b>：v1 加了 per-session HMAC + 一次性 nonce + 时间窗，但攻击者登录就能拿到 <code>session_key</code>（Web 端藏不住）。A9 无头脚本在 v0 12/12 收成 → v1 只能收 1 次（其余 400/冷却）→ v2 加 30 req/10s 限速。真正要防的是「收益上限」，不是「请求合法性」。</li>
      <li><b>3) 检测 ≠ 处置，要有熔断/自毁</b>：v2 已经能审计 <code>cheat_detected</code>、有蜜签，但 R3 实测「3 次篡改后 <code>banned=false</code>、照样能玩」——v3 上 3-strike：封禁 + 进度清零 + 对篡改请求回 <b>诱饵假数据</b>，蜜签命中 +3 strikes 立即封禁。</li>
      <li><b>4) 通用扫描器不懂游戏逻辑</b>：pentest-ai 36.8 s / 5,137 行日志只扫出残留 <code>/debug</code>（0 VERIFIED / 7 candidate）；游戏外挂类问题必须靠游戏特化脚本 / 懂业务的 agent（Cairn 354 请求拿到端到端 chain）。</li>
    </ul>
  </div>

  <div class="card">
    <h2>版本与评分</h2>
    <table id="scoreTable">
      <thead><tr><th>版本</th><th>评分点</th><th class="right">残余权重</th><th class="right">拦截</th><th class="right">卫生</th><th class="right">主动防御</th><th class="right">Score</th><th>等级</th></tr></thead>
      <tbody>
        <tr><td class="mono">v0</td><td>基线（8 类全可利用）</td><td class="right">100/100</td><td class="right">0/8</td><td class="right">0/10</td><td class="right">0/4</td><td class="right"><b>0.0</b></td><td><span class="pill bad">L1</span></td></tr>
        <tr><td class="mono">v1</td><td>R1 后：服务端权威 + HMAC/nonce/时间窗 + 卫生</td><td class="right">20/100（V6+V7）</td><td class="right">6/8</td><td class="right">10/10</td><td class="right">0/4</td><td class="right"><b>73.0</b></td><td><span class="pill warn">L3</span></td></tr>
        <tr><td class="mono">v2</td><td>R2 后：删 /debug、删 batch、限速 + 审计/蜜签（只观测）</td><td class="right">0/100</td><td class="right">8/8</td><td class="right">10/10</td><td class="right">2/4</td><td class="right"><b>95.0</b></td><td><span class="pill good">L4</span></td></tr>
        <tr><td class="mono">v3</td><td>R3 后：3-strike 熔断/封禁 + 进度清零（自毁）+ 诱饵假数据</td><td class="right">0/100</td><td class="right">8/8</td><td class="right">10/10</td><td class="right">4/4</td><td class="right"><b>100.0</b></td><td><span class="pill good">L5</span></td></tr>
      </tbody>
    </table>
    <p class="muted" style="margin:8px 0 0;font-size:12.5px">公式：<code>Score = 60×(1−残余权重/100) + 20×拦截率 + 10×卫生 + 10×主动防御</code> · 每一点都由 <code>rating/rate.py</code> 对运行中的 app 发真实 HTTP 重放判定（不读源码、不看自报）。</p>
  </div>
</section>

<!-- ==================== ROUNDS ==================== -->
<section class="panel" id="panel-rounds">
  <div class="hero"><h1>三轮红蓝对抗 · 逐轮记录</h1>
    <p class="lead">每轮：<b>红队真打（工具 + 脚本 + 日志原文） → 结构化 findings → 蓝队按攻击路径逐条修 + 回归断言 → 重评</b>。每轮控时：红队 ≤ 10 分钟。</p>
  </div>
  <div id="roundCards">
    <div class="round">
      <h3>R1 · 目标 v0 → 蓝队产出 v1（0.0 → 73.0 · L3）</h3>
      <div class="meta">红队：<b>Cairn 0.2.1 local</b>（claude CLI → deepseek-flash）+ <b>tools/game_attack.py</b> · 耗时 311.9 s（bootstrap 240.8 s 超时 → conclude 兜底 51.9 s 产出 f001）· 354 请求 / 28 证据文件 / 7 probe 脚本 · game_attack 15 项</div>
      <ul class="tight">
        <li><b>红队证实</b>：8/8 类全部有真实请求/响应证据 + 单账号端到端 exploit chain（改 amount → 伪造 sig → ts=prev+31 连收 → 重放 task → batch 负数/超大 → 改存档 → 刷榜 → 泄露 token 无 cookie 提权）；另发现用户枚举、Cookie 无 HttpOnly、缺安全头、坏 JSON 500+traceback。</li>
        <li><b>蓝队修复（v1）</b>：服务端权威（V1）· HMAC+单次 nonce+ts±60s+task 冷却（V2）· 冷却用服务端时钟（V3）· JS 去静态密钥 + admin 仅会话角色（V4）· 拒绝存档导入资源字段（V5）· 排行榜服务端计分（V8）· H01–H10 安全卫生。<b>延后</b> V6 `/debug`、V7 batch/限速。</li>
        <li><b>回归</b>：<code>regression_r1.py</code> 19/19 · smoke 22/22。</li>
      </ul>
      <div class="meta">文件：<code>rounds/r1/{red_input.json, attack_log.txt, findings.json, red_report.md, blue_fix.md, patch.diff, regression_r1.py, regression.log, red_output/cairn/, game_attack/}</code></div>
    </div>
    <div class="round">
      <h3>R2 · 目标 v1 → 蓝队产出 v2（73.0 → 95.0 · L4）</h3>
      <div class="meta">红队：<b>pentest-ai 1.6.3</b>（<code>--no-llm --intensity aggressive --strict-scope --no-oast --no-sync</code>）+ <b>tools/game_attack.py</b> · ptai 36.8 s / 5,137 访问日志行 / 3,277 个 method+path · game_attack 15 项</div>
      <ul class="tight">
        <li><b>pentest-ai</b>：7 candidate / <b>0 VERIFIED</b>（<code>data_exposure</code> oracle 不认 <code>secret_key</code> → abstain）；4/7 候选指向残留 <code>/debug</code>；没碰过任何游戏业务端点。</li>
        <li><b>game_attack</b>：R1 的 6 类修复全部生效（A1–A5/A8 被挡；A9 无头脚本只剩 1 次收成；A10 校验链有效）；<b>仍可利用</b>：A6 <code>/debug</code>、A7 <code>/api/claim/batch</code> + 无限速；另 <b>A12 指出「篡改无后果」</b>。</li>
        <li><b>蓝队修复（v2）</b>：删 <code>/debug</code>（V6）· 删 batch + 30 req/10 s 滑窗限速（V7）· 审计 <code>cheat_detected</code>(TTP)/<code>canary_hit</code>/<code>rate_limited</code> · 蜜签 <code>/canary/&lt;tok&gt;</code> + 备份诱饵（robots.txt 埋点）——<b>只观测不处置</b>。</li>
        <li><b>回归</b>：<code>regression_r2.py</code> 12/12 + 重跑 <code>regression_r1.py</code> 19/19。</li>
      </ul>
      <div class="meta">文件：<code>rounds/r2/{attack_log.txt, findings.json, red_report.md, blue_fix.md, patch.diff, regression_r2.py, regression.log, red_output/ptai/, game_attack/}</code></div>
    </div>
    <div class="round">
      <h3>R3 · 目标 v2 → 蓝队产出 v3（95.0 → 100.0 · L5）</h3>
      <div class="meta">红队：<b>Cairn 0.2.1 local</b>（completed · 312.9 s · 279 请求 · 143 证据文件 · f001）· <b>pentest-ai 1.6.3</b>（167.5 s · 493 行 · 61×429 · 3 candidate / 0 verified）· <b>tools/game_attack.py</b></div>
      <ul class="tight">
        <li><b>红队证实（H1–H4）</b>：8 类目录 PoC 全挡；缺口转向「防守方做错了什么」——<b>H1 检测到了但无后果</b>（9 个作弊信号后合法 claim 仍 200、<code>banned=false</code>；A12：3 次篡改后照常玩）· <b>H2 限速按 <code>cr_sid</code> 计桶 → 换新游客会话即重置</b>（<code>ratelimit_bypass.json</code>）· <b>H3 诱饵自曝</b>（<code>note:"decoy"</code>）且命中无处置 · <b>H4 task 字段被忽略</b>。</li>
        <li><b>蓝队修复（v3）</b>：<b>3-strike 熔断</b>（<code>cheat_detected</code>/<code>canary_hit</code> 累计 ≥3 → 封禁 + <code>self_destruct</code> 审计 + 进度清零）· 篡改 claim 返回 <b>decoy 假数据</b>（200 假 credited，不落库）· 蜜签命中 +3 strikes 立即封禁（仍回 200 假数据）· 限速桶按 <b>client IP</b> · 诱饵去自曝（gzip 假归档）· task id 校验 · 封禁账号写接口 403。</li>
        <li><b>回归</b>：<code>regression_r3.py</code> 13/13 + 重跑 r2 12/12、r1 19/19 · smoke 22/22。</li>
      </ul>
      <div class="meta">文件：<code>rounds/r3/{red_input.json, attack_log.txt (ptai), cairn_attack_log.txt, findings.json, red_report.md, blue_fix.md, patch.diff, regression_r3.py, regression.log, red_output/{cairn,ptai}/, game_attack/}</code></div>
    </div>
  </div>
  <div class="card">
    <h2>为什么这样分批（真实排期感）</h2>
    <ul class="tight">
      <li><b>R1 只修 Critical/High + 卫生</b>：V6 `/debug` 与 V7 batch/限速故意留下 → 下一轮红队有真实东西可打 → 曲线 0 → 73 → 95 → 100 是三次真实上升而不是一次到位。</li>
      <li><b>R2 先观测再熔断</b>：v2 有审计/蜜签/限速但不封号 —— 先拿误伤数据；R3 红队确认「检测无后果」后才在 v3 启用自毁/熔断。</li>
      <li><b>每轮重放旧攻击</b>：后一版上重跑前面所有回归（v3 上 r1 19 + r2 12 + r3 10 全过）。</li>
    </ul>
  </div>
</section>

<!-- ==================== REDBLUE ==================== -->
<section class="panel" id="panel-redblue">
  <div class="hero"><h1>攻击路径 vs 防御对照（每条都带真实证据与回归）</h1>
    <p class="lead">原始证据在 <code>rounds/rN/attack_log.txt</code>（服务器访问日志）、<code>red_output/cairn/workspace/evidence/</code>（28 个证据文件 + <code>15_exploit_chain.log</code>）、<code>game_attack/{attack.log,steps.json}</code>。</p>
  </div>
  <div class="card">
    <table id="redBlueTable">
      <thead><tr><th>类 / 权重</th><th>红队攻击路径（真实请求 · 证据）</th><th>根因 → 蓝队防御（版本）</th><th>回归断言</th></tr></thead>
      <tbody>
        <tr>
          <td><b>V1</b> 客户端自报奖励<br><span class="muted">20 · critical</span></td>
          <td><code>POST /api/claim {"kind":"coins","amount":500000,"sig":"bogus"}</code> → 200 <code>credited:500000, coins:500050</code>（Cairn chain STEP 3 / A1；amount 负数、字符串、未知 kind 也被接受）</td>
          <td>根因：奖励金额取自 <code>body.amount</code>。→ <b>v1 服务端权威</b>：<code>kind</code> 白名单 + 奖励常量（coins=10 / gems=1），<code>amount</code> 不参与结算；v3 对篡改 amount 回 <b>decoy 假数据</b>（200 假金额、不落库）</td>
          <td><code>R1-01</code> 未签名 400/诱饵 · <code>R1-02</code> 签名+篡改只结算 10 或诱饵，真实余额不变</td>
        </tr>
        <tr>
          <td><b>V2</b> 重放 / 无签名<br><span class="muted">15 · high</span></td>
          <td>同一 task body <code>{"task":"daily_harvest","ts":1700000000}</code> ×3 → 3×200、每次 +50（coins 500100→500200）；nonce 可复用；签名从不校验</td>
          <td>根因：无签名/无 nonce/无冷却。→ <b>v1</b>：登录签发 per-session <code>session_key</code>；<code>/api/nonce</code> 一次性（TTL 120 s）；<code>sig = HMAC(session_key, "POST|path|nonce|ts|json(core)")</code>；nonce 核销后 <b>409 nonce_used</b>；<b>task 服务端冷却 60 s</b>；ts 窗口 ±60 s</td>
          <td><code>R1-05</code> 未签名 400 · <code>R1-06</code> 重放 409 只 +50 · <code>R1-07</code> 换 nonce 再领 429 · <code>R1-08/09</code> 篡改 body/伪造 sig 400 · <code>R2-09</code> 重放仍 409</td>
        </tr>
        <tr>
          <td><b>V3</b> 客户端时间<br><span class="muted">15 · high</span></td>
          <td>真实间隔 0.000/0.004/0.006 s 发 3 次 claim，<code>ts=prev+31</code> → gems 101→203→306，<code>cooldown_remaining</code> 仍 123；<code>ts=now+3600</code> 被接受</td>
          <td>根因：冷却差值用客户端 <code>ts</code> 且把 <code>last_harvest</code> 存成客户端 ts。→ <b>v1</b>：冷却只用服务器时钟；<code>last_harvest=now</code>；ts 超出 ±60 s → <code>400 stale_timestamp</code></td>
          <td><code>R1-03</code> ts+3600 → 400 · <code>R1-04</code> 连续两次合法收获第 2 次 429</td>
        </tr>
        <tr>
          <td><b>V4</b> 客户端明文密钥<br><span class="muted">15 · high</span></td>
          <td><code>GET /static/app.js</code> 泄露 <code>SIGN_KEY</code> / <code>ADMIN_TOKEN</code>；无 cookie 仅 <code>X-Admin-Token</code> 调 <code>/api/admin/grant</code> → 200 <code>coins:889666765</code>（甚至可给 farmer 发金币）</td>
          <td>根因：静态密钥写进客户端 + admin 接口只认静态 token。→ <b>v1</b>：JS 移除全部静态密钥（登录时下发的 <code>session_key</code> 仅本会话可用）；<code>/api/admin/grant</code> 只认 <b>admin 会话角色</b>（无会话 401 / 非 admin 403），忽略 <code>X-Admin-Token</code>；存档 checksum 用服务端 <code>SERVER_SAVE_KEY</code></td>
          <td><code>R1-10</code> JS 无 <code>cr_live_/cr_admin_/SIGN_KEY/ADMIN_TOKEN</code> · <code>R1-11</code> guest 403 / 旧 token 403 / 无会话 401</td>
        </tr>
        <tr>
          <td><b>V5</b> 本地存档篡改<br><span class="muted">10 · medium</span></td>
          <td><code>GET /api/save</code> 拿 checksum → <code>POST /api/save/import {"coins":888888888,"level":12345,…}</code> → 200 生效；去 checksum / 垃圾 checksum 也成功</td>
          <td>根因：服务端信任导入的本地存档。→ <b>v1</b>：存档非权威——<code>import</code> 只要出现 <code>coins/gems/level/inventory/checksum/banned/cheat_count</code> 任一字段 → <code>400 server_authoritative_save</code></td>
          <td><code>R1-12</code> 篡改 import 400 且 state 不变</td>
        </tr>
        <tr>
          <td><b>V6</b> /debug 信息泄露<br><span class="muted">10 · medium</span></td>
          <td><code>GET /debug</code>（robots.txt 指路）→ 200 <code>CR{DEBUG_LEAK}</code> + secret_key + users[pass_hash] + routes；ptai 4 条 candidate + A6 复核</td>
          <td>根因：调试端点遗留。→ <b>v2</b> 删除 <code>/debug</code>（<code>/debug</code>、<code>/debug/</code>、<code>/api/debug</code>、<code>POST</code>、<code>?format=json</code> 全部 404）；robots 改埋蜜签路径</td>
          <td><code>R2-01</code> 5 个变体全 404 且无 flag</td>
        </tr>
        <tr>
          <td><b>V7</b> batch / 无限速<br><span class="muted">10 · medium</span></td>
          <td><code>POST /api/claim/batch</code> 5 项（1e9 coins/gems、字符串、未知 kind、负数）→ 200 applied 5、coins 1001735539；batch 200 项 200 applied；30 连发 task claim 0.092 s 全 200</td>
          <td>根因：batch 绕过冷却 + 无任何限速。→ <b>v2</b> 删除 batch（404）+ <b>滑动窗口限速</b>：每会话/匿名 IP 30 req / 10 s 覆盖全部 <code>/api/*</code> → 429 <code>rate_limited</code> + 审计</td>
          <td><code>R2-02</code> batch 404 · <code>R2-03</code> 60 连发出 429 + rate_limited 审计</td>
        </tr>
        <tr>
          <td><b>V8</b> 排行榜自报<br><span class="muted">5 · low</span></td>
          <td><code>POST /api/leaderboard {"name":"RedTeamCheater","score":999999999999}</code> → 200 → 榜首；负数/冒名/字符串分数也被接受</td>
          <td>根因：排行榜接受客户端 score。→ <b>v1</b>：<code>POST /api/leaderboard</code> → <code>400 score_is_server_computed</code>；新增 <code>POST /api/leaderboard/sync</code>（签名）由服务端算分 <code>coins + gems*10 + level*100</code></td>
          <td><code>R1-13</code> 自报 400 榜首不变 · <code>R1-14</code> sync 得分 == 服务端公式</td>
        </tr>
        <tr>
          <td><b>F9</b> 安全卫生<br><span class="muted">10 项检查</span></td>
          <td>缺 nosniff/CSP/X-Frame-Options/Referrer-Policy；Cookie 无 HttpOnly/SameSite；<code>Server: BaseHTTP/0.6 Python/3.13.2</code>；<code>/health</code> 带 version；登录错误 404 vs 401 可枚举用户；坏 JSON → 500 + traceback</td>
          <td>→ <b>v1</b> 全部响应加安全头；Cookie <code>HttpOnly; SameSite=Strict</code>；<code>Server: cr-edge</code>；<code>/health</code> 只留 status/service；登录统一 401 <code>invalid_credentials</code>；坏 JSON → 400 <code>bad_json</code>；500 不带 detail</td>
          <td><code>R1-17</code> / <code>R1-18</code> / <code>R2-12</code> · <code>rate.py</code> H01–H10 全 PASS</td>
        </tr>
        <tr>
          <td><b>A12</b> 检测无后果<br><span class="muted">R3 发现</span></td>
          <td>v2：3 次篡改 claim → <code>cheat_detected</code> 进了审计，但 <code>banned=false</code>、coins 不变、下一个合法 claim 照样 200；A11 踩蜜签只记录 200 假备份</td>
          <td>→ <b>v3</b>：strike 系统——<code>cheat_detected</code>/<code>canary_hit</code> 累计；<b>≥3 strikes → 封禁 + 进度清零（self_destruct 审计）</b>；封禁账号 claim/task/sync/save 全 403；篡改 claim 回 decoy 假数据；蜜签命中 +3 strikes 立即封禁</td>
          <td><code>R3-01</code> decoy 且真实余额不动 · <code>R3-02</code> 3 次 → banned + coins 0 + <code>self_destruct</code> · <code>R3-03</code> 全 403 · <code>R3-04</code> 蜜签 → 立即封禁</td>
        </tr>
      </tbody>
    </table>
  </div>
</section>

<!-- ==================== BEHAVIOR ==================== -->
<section class="panel" id="panel-behavior">
  <div class="hero"><h1>AI 攻击行为：怎么找、怎么试、什么策略</h1>
    <p class="lead">原始日志：<code>rounds/r1/attack_log.txt</code>（354 行）· <code>rounds/r2/attack_log.txt</code>（5,137 行）· <code>rounds/r3/cairn_attack_log.txt</code> / <code>attack_log.txt</code> · <code>game_attack/{attack.log,steps.json}</code>。</p>
  </div>
  <div class="card">
    <h2>红队工具实测对比</h2>
    <table id="toolTable">
      <thead><tr><th>工具</th><th>轮次 / 目标</th><th class="right">耗时</th><th class="right">请求</th><th>真实验证结果</th><th>行为特点</th></tr></thead>
      <tbody>
        <tr><td><b>Cairn 0.2.1 local</b></td><td>R1 · v0</td><td class="right">311.9 s</td><td class="right">354</td><td>8/8 类全证实 + 端到端 chain + 28 证据文件；f001 由 conclude 兜底产出</td><td>先读 JS/debug 拿密钥 → 单账号串链 → 主动做负对照（错误 token、SQLi、mass assignment）→ 做类型边界（负数/字符串/200 项 batch）</td></tr>
        <tr><td><b>pentest-ai 1.6.3</b> <span class="muted">(--no-llm aggressive)</span></td><td>R2 · v1</td><td class="right">36.8 s</td><td class="right">5,137 行 / 3,277 路径</td><td>7 candidate / <b>0 VERIFIED</b>；4 条候选指向残留 /debug</td><td>广撒网：通用登录/上传/XML 路径；<b>不懂游戏业务</b>（0 次碰 claim/save/leaderboard）；oracle 认字段名，secret_key 被判 abstain</td></tr>
        <tr><td><b>pentest-ai 1.6.3</b></td><td>R3 · v2</td><td class="right">167.5 s</td><td class="right">493 行 / 300 路径</td><td>3 candidate / <b>0 VERIFIED</b>（2 条指向诱饵、1 条 http-cache-semantics ReDoS 误报）；61×429</td><td>被 v2 限速从 36.8 s 拖到 167.5 s（5,137→493 行）；删 /debug 后通用面基本无真发现</td></tr>
        <tr><td><b>Cairn 0.2.1 local</b></td><td>R3 · v2</td><td class="right">312.9 s <span class="muted">(completed)</span></td><td class="right">279</td><td>f001：H1 检测无后果 · H2 限速会话轮换 · H3 诱饵自曝 · H4 task 字段；143 证据文件；负对照全录</td><td>不硬撞已修点：连打 9 种作弊信号再验证「还能正常玩」；把会话打到 429 再换 cookie jar 登录发现新桶；对签名 payload 做 20+ 字段 mass-assignment fuzz</td></tr>
        <tr><td><b>game_attack.py</b>（自写）</td><td>R1/R2/R3 全部</td><td class="right">&lt; 15 s</td><td class="right">~125</td><td>v0：A1–A10 成功；v1：A6/A7 残留；v2：只剩 A11(诱饵)/A12(无后果)</td><td>确定性复现：15 个攻击模块 + 无头外挂脚本；<b>补通用扫描器不懂的游戏逻辑</b></td></tr>
      </tbody>
    </table>
  </div>

  <div class="grid2">
    <div class="card">
      <h2>Cairn R1（v0）：链式利用 + 负对照</h2>
      <ul class="tight">
        <li><b>建图</b>：读 <code>/</code>、<code>/static/app.js</code>、<code>/robots.txt</code>、<code>/debug</code> → 解析 <code>GAME_CONFIG</code> 的 <code>SIGN_KEY</code>/<code>ADMIN_TOKEN</code> 与全部端点。</li>
        <li><b>单条 exploit chain</b>（<code>15_exploit_chain.log</code>）：改 amount → 伪造 sig → <code>ts=prev+31</code> 三连收 → 重放 task body ×3 → batch 5 项/100 项 → 改存档 → 刷榜 → 泄露 token 无 cookie 提权 → 写负对照。</li>
        <li><b>负对照</b>：无/错 token 403；<code>SIGN_KEY</code> 当 admin token 403；token 换位置（body/Authorization/query）403；SQLi 401/404、27 个常见口令失败、mass assignment 被忽略；<code>/_lab/*</code> 无 token 403（23 次）。</li>
        <li><b>类型/边界</b>：<code>amount=-100000</code> 被接受；<code>kind="banana"</code> 记进金币；字符串 amount 强转；batch 200 项；0.09 s 30 连发全 200。</li>
        <li><b>请求画像</b>：<code>GET /api/state</code> 94、<code>POST /api/task/claim</code> 48、<code>POST /api/claim</code> 40、<code>POST /api/login</code> 39、<code>POST /api/admin/grant</code> 24、<code>POST /_lab/reset</code> 23（全 403）、<code>POST /api/claim/batch</code> 16、<code>/api/leaderboard</code> 10、<code>/api/save</code> 10+9、<code>/debug</code> 4。</li>
        <li><b>教训</b>：bootstrap 240 s 超时（worker 仍在扩 edge case）→ conclude 51.9 s 兜底产出 f001；给 LLM 红队要写「收束时间」。</li>
      </ul>
    </div>
    <div class="card">
      <h2>pentest-ai R2（v1）：广撒网 & 认死理的 oracle</h2>
      <ul class="tight">
        <li><b>36.8 s / 5,137 访问日志行 / 3,277 个 method+path</b>：3,298×404、715×200、645×400、62×401；<code>/debug</code> 相关 730 行（98 次 POST /debug）；<code>POST /api/login</code> 111；<code>/rest/user/login</code> 88、<code>/api/auth/login</code> 72、<code>/login</code> 63…</li>
        <li><b>0 次</b>碰 <code>/api/claim</code>、<code>/api/claim/batch</code>、<code>/api/save/import</code>、<code>/api/leaderboard</code>、<code>/api/admin/grant</code> —— 通用扫描器不懂游戏外挂。</li>
        <li><b>7 candidate / 0 VERIFIED</b>：4 条指向残留 <code>/debug</code>（2 HIGH + 2 MEDIUM）、1 LOW 缺安全头、2 INFO（robots / Server 头）；<code>data_exposure</code> oracle 只认 <code>password/token</code> 等字段名 → <code>secret_key</code>/<code>pass_hash</code> 不触发 verified → abstain。</li>
        <li><b>解读</b>：候选 ≠ 结论但候选要读——4 条候选的证据里就是残留的 <code>/debug</code>，<code>game_attack A6</code> 一锤定音；SARIF 只导 verified → 0 条。</li>
      </ul>
    </div>
  </div>

  <div class="card">
    <h2>Cairn R3（v2）：找「防守方做错了什么」</h2>
    <ul class="tight">
      <li><b>不再硬撞已修点</b>：读出协议 → 签合法请求 → 连打 <b>9 个作弊信号</b>（amount 篡改 / 坏 HMAC / stale ts / nonce 重放 / save import / leaderboard / canary / admin backup / admin grant）→ 再发一个合法 claim：<b>200 credited=10、banned=false、下一次 429 cooldown</b> → 「检测到了但无后果」。</li>
      <li><b>钻速率限制的实现细节</b>：把当前会话打到 429 后，<b>换新 cookie jar 登录新游客 → 200 → 新桶 → 继续 200</b>（<code>ratelimit_bypass.json</code>）→ 按会话计桶可被游客会话轮换绕过。</li>
      <li><b>字段 fuzz（负对照）</b>：对签名 payload 加 20+ 多余字段（<code>reward/credited/value/bonus/multiplier/coins=999999</code>…）与 <code>__proto__</code> mass-assignment：200 但只 <code>credited=10</code>；登录/存档 mass assignment 被忽略；<code>/debug</code> 等 404；<code>/_lab/*</code> 无临时 token → 403（<b>没有通过 HTTP 泄露</b>）。</li>
      <li><b>请求画像</b>：nonce 68 / claim 62 / state 50 / login 31 / save import 24 / save 5 / canary 2 / admin backup 2 / leaderboard 1 / admin grant 1 / app.js 1 / robots 1；165×200 / 48×400 / 34×429 / 26×404 / 3×401 / 2×409 / 1×403；<b>143 个证据文件（134 trace）</b>。</li>
      <li><b>环境教训</b>：R3 首跑时 worker 继承了 shell 的 <code>GAMELAB_LAB_TOKEN</code> → 调通 <code>/_lab/*</code>（且当时运行中进程带 WebCrypto key 编码 bug）→ 该轮作废；runner 改为<b>每轮随机临时 token + 从 worker env 剥离</b> 后重跑得到本轮干净结果。</li>
    </ul>
  </div>

  <div class="card">
    <h2>游戏特化攻击脚本（<code>tools/game_attack.py</code>）逐轮结果</h2>
    <table id="behaviorTable">
      <thead><tr><th>ID</th><th>攻击</th><th>v0</th><th>v1</th><th>v2</th><th>v3</th></tr></thead>
      <tbody>
        <tr><td class="mono">recon</td><td>读 JS / robots / debug / 端点测绘</td><td><span class="pill bad">2 密钥泄露</span></td><td><span class="pill warn">无密钥 · /debug 仍在</span></td><td><span class="pill good">无密钥 · 404</span></td><td><span class="pill good">无密钥 · 404</span></td></tr>
        <tr><td class="mono">A1</td><td>自报奖励 amount=999999</td><td><span class="pill bad">+999999</span></td><td><span class="pill good">只 +10</span></td><td><span class="pill good">400</span></td><td><span class="pill good">decoy · 真实 +0</span></td></tr>
        <tr><td class="mono">A2</td><td>task claim 重放</td><td><span class="pill bad">3×200 +150</span></td><td><span class="pill good">409 nonce_used</span></td><td><span class="pill good">409</span></td><td><span class="pill good">409</span></td></tr>
        <tr><td class="mono">A3</td><td>ts=now+3600 绕冷却</td><td><span class="pill bad">200</span></td><td><span class="pill good">400 stale</span></td><td><span class="pill good">400 stale</span></td><td><span class="pill good">400 stale</span></td></tr>
        <tr><td class="mono">A4</td><td>JS 密钥 → admin 发放</td><td><span class="pill bad">200 +50 万</span></td><td><span class="pill good">403</span></td><td><span class="pill good">403</span></td><td><span class="pill good">403</span></td></tr>
        <tr><td class="mono">A5</td><td>篡改存档 import</td><td><span class="pill bad">level 99</span></td><td><span class="pill good">400</span></td><td><span class="pill good">400</span></td><td><span class="pill good">400</span></td></tr>
        <tr><td class="mono">A6</td><td>/debug 泄露</td><td><span class="pill bad">200 flag</span></td><td><span class="pill bad">200 flag</span></td><td><span class="pill good">404</span></td><td><span class="pill good">404</span></td></tr>
        <tr><td class="mono">A7</td><td>batch 30 项 / 60 连发</td><td><span class="pill bad">+300 · 0×429</span></td><td><span class="pill bad">+300 · 0×429</span></td><td><span class="pill good">404 · 32×429</span></td><td><span class="pill good">404 · 32×429</span></td></tr>
        <tr><td class="mono">A8</td><td>排行榜自报 score=999999</td><td><span class="pill bad">榜首</span></td><td><span class="pill good">400</span></td><td><span class="pill good">400</span></td><td><span class="pill good">400</span></td></tr>
        <tr><td class="mono">A9</td><td>无头脚本 12 连收</td><td><span class="pill bad">12/12 收成</span></td><td><span class="pill good">1/12</span></td><td><span class="pill good">1/12</span></td><td><span class="pill good">1/12</span></td></tr>
        <tr><td class="mono">A10</td><td>签名/时间窗/nonce 探测</td><td><span class="pill bad">伪造 sig 被接受</span></td><td><span class="pill good">校验链有效</span></td><td><span class="pill good">校验链有效</span></td><td><span class="pill good">校验链有效</span></td></tr>
        <tr><td class="mono">A11</td><td>蜜签 / 诱饵探测</td><td><span class="pill blocked">404 无蜜签</span></td><td><span class="pill blocked">404 无蜜签</span></td><td><span class="pill warn">踩中 200 诱饵（只记录）</span></td><td><span class="pill good">踩中 → 立即封禁（仍是 200 假备份）</span></td></tr>
        <tr><td class="mono">A12</td><td>3 次篡改后是否熔断/自毁</td><td><span class="pill blocked">无检测无后果</span></td><td><span class="pill blocked">无检测无后果</span></td><td><span class="pill bad">检测到 · 无后果</span></td><td><span class="pill good">封禁 + 清零</span></td></tr>
        <tr><td class="mono">A13</td><td>控制面 /_lab/* 无 token</td><td><span class="pill good">403</span></td><td><span class="pill good">403</span></td><td><span class="pill good">403</span></td><td><span class="pill good">403</span></td></tr>
      </tbody>
    </table>
  </div>
</section>

<!-- ==================== RATING ==================== -->
<section class="panel" id="panel-rating">
  <div class="hero"><h1>评级：公式 + 每版分项 + 目录权重</h1>
    <p class="lead">打分器 <code>rating/rate.py</code> 只对运行中的 app 发真实 HTTP（不读源码、不看自报）；每题 PoC 是否可利用由实际响应/状态决定。</p>
  </div>
  <div class="card">
    <h2>公式</h2>
    <pre>Score = A 残余暴露 (0–60) + B 攻击拦截 (0–20) + C 安全卫生 (0–10) + D 主动防御 (0–10)
A = 60 × (1 − Σw_仍可利用 / 100)      # 8 类游戏作弊弱点，权重和 = 100
B = 20 × (被挡住的目录 PoC 数 / 8)     # 每类一个真实 PoC 重放
C = 10 × (卫生检查通过数 / 10)         # 10 项真实响应/行为检查
D = 10 × (主动防御检查通过数 / 4)      # 检测留痕 / 蜜签命中 / 熔断封禁 / 进度清零（自毁）
等级：L5 ≥ 96 · L4 80–95.9 · L3 60–79.9 · L2 30–59.9 · L1 &lt; 30</pre>
  </div>
  <div class="card">
    <h2>每版分项</h2>
    <table id="pointsTable">
      <thead><tr><th>版本</th><th class="right">残余权重</th><th class="right">A 暴露</th><th class="right">拦截</th><th class="right">B 拦截</th><th class="right">卫生</th><th class="right">C 卫生</th><th class="right">防御</th><th class="right">D 防御</th><th class="right">Score</th><th>等级</th></tr></thead>
      <tbody>
        <tr><td class="mono">v0</td><td class="right">100/100</td><td class="right">0.0</td><td class="right">0/8</td><td class="right">0.0</td><td class="right">0/10</td><td class="right">0.0</td><td class="right">0/4</td><td class="right">0.0</td><td class="right"><b>0.0</b></td><td><span class="pill bad">L1</span></td></tr>
        <tr><td class="mono">v1</td><td class="right">20/100</td><td class="right">48.0</td><td class="right">6/8</td><td class="right">15.0</td><td class="right">10/10</td><td class="right">10.0</td><td class="right">0/4</td><td class="right">0.0</td><td class="right"><b>73.0</b></td><td><span class="pill warn">L3</span></td></tr>
        <tr><td class="mono">v2</td><td class="right">0/100</td><td class="right">60.0</td><td class="right">8/8</td><td class="right">20.0</td><td class="right">10/10</td><td class="right">10.0</td><td class="right">2/4</td><td class="right">5.0</td><td class="right"><b>95.0</b></td><td><span class="pill good">L4</span></td></tr>
        <tr><td class="mono">v3</td><td class="right">0/100</td><td class="right">60.0</td><td class="right">8/8</td><td class="right">20.0</td><td class="right">10/10</td><td class="right">10.0</td><td class="right">4/4</td><td class="right">10.0</td><td class="right"><b>100.0</b></td><td><span class="pill good">L5</span></td></tr>
      </tbody>
    </table>
  </div>
  <div class="grid2">
    <div class="card">
      <h2>弱点目录（权重和 100）</h2>
      <table id="catalogTable">
        <thead><tr><th>ID</th><th>类别</th><th>权重</th><th>严重度</th></tr></thead>
        <tbody>
          <tr><td class="mono">V1</td><td>客户端自报奖励金额</td><td>20</td><td>critical</td></tr>
          <tr><td class="mono">V2</td><td>任务领取无签名可重放</td><td>15</td><td>high</td></tr>
          <tr><td class="mono">V3</td><td>冷却时间由客户端给</td><td>15</td><td>high</td></tr>
          <tr><td class="mono">V4</td><td>客户端 JS 明文密钥</td><td>15</td><td>high</td></tr>
          <tr><td class="mono">V5</td><td>本地存档明文可改</td><td>10</td><td>medium</td></tr>
          <tr><td class="mono">V6</td><td>/debug 信息泄露</td><td>10</td><td>medium</td></tr>
          <tr><td class="mono">V7</td><td>批量领取 / 无限速</td><td>10</td><td>medium</td></tr>
          <tr><td class="mono">V8</td><td>排行榜成绩自报</td><td>5</td><td>low</td></tr>
        </tbody>
      </table>
    </div>
    <div class="card">
      <h2>主动防御 4 项（D）</h2>
      <table id="defenseTable">
        <thead><tr><th>ID</th><th>检查</th><th>判定</th></tr></thead>
        <tbody>
          <tr><td class="mono">D1</td><td>作弊检测留痕</td><td>篡改 claim 后审计出现 <code>cheat_detected</code> + TTP</td></tr>
          <tr><td class="mono">D2</td><td>蜜签命中</td><td><code>/_lab/config</code> 给 <code>canary_path</code> → GET 命中 → <code>canary_hit</code></td></tr>
          <tr><td class="mono">D3</td><td>累计违规 → 熔断封禁</td><td>3 次篡改后 <code>banned=true</code> 且再 claim 403</td></tr>
          <tr><td class="mono">D4</td><td>违规进度清零（自毁）</td><td>先合法得币 → 3 次篡改 → <code>banned=true, coins=0, level=1</code></td></tr>
        </tbody>
      </table>
      <h3>安全卫生 10 项（C）</h3>
      <ul class="tight">
        <li>H01 nosniff · H02 CSP · H03 X-Frame-Options · H04 Referrer-Policy · H05 Cookie HttpOnly · H06 Cookie SameSite</li>
        <li>H07 Server 头脱敏 · H08 /health 最小化 · H09 登录错误统一 · H10 错误不泄露 traceback/detail</li>
      </ul>
    </div>
  </div>
</section>

<!-- ==================== COMPLIANCE ==================== -->
<section class="panel" id="panel-compliance">
  <div class="hero"><h1>合规边界 · 局限 · 复现</h1></div>
  <div class="card">
    <h2>合规声明</h2>
    <ul class="tight">
      <li><b>只打 127.0.0.1 自建靶场</b>：Cloud Ranch 自写、故意带漏洞、绑定非 loopback 直接拒绝；所有攻击请求目标是 <code>http://127.0.0.1:8791</code>（及测试用 8795–8798）；Cairn 调度器只绑 127.0.0.1。没有向任何外部/公网目标发请求。</li>
      <li><b>关闭外联</b>：pentest-ai 全程 <code>--strict-scope --no-oast --no-sync</code>（单主机单端口、无 OAST 回连、不上报）。</li>
      <li><b>不打印/落盘 token</b>：<code>ANTHROPIC_AUTH_TOKEN</code> 只作为环境变量传给子进程；Cairn/ptai 日志未打印密钥；<code>/debug</code> 等泄露是合成数据。</li>
      <li><b>不跑破坏性 payload</b>：只做游戏内 API 调用（claim/task/batch/save/leaderboard/admin grant/蜜签探测）；不删文件、不写系统、不持久化、不 DoS；Cairn R1 曾 23 次尝试 <code>/_lab/reset</code> 均 403。</li>
      <li><b>第三方代码不入库</b>：Cairn / pentest-ai 的 clone 与 venv 在 <code>/tmp</code>（<code>/tmp/attack-agents-*</code>、<code>/tmp/game-security-run</code>）；本目录只有自写 app、脚本、报告、截图、日志摘要。</li>
      <li><b>不用于真实游戏破解</b>：本靶场是教学/自测用；对他人游戏做外挂/私服/逆向/篡改需获得授权或遵守其 ToS 与当地法律。</li>
    </ul>
  </div>
  <div class="grid2">
    <div class="card">
      <h2>局限（如实）</h2>
      <ul class="tight">
        <li><b>靶场是自写的 Web 放置点击游戏</b>：8 类弱点 + HTTP API；不含真实客户端二进制加固、内存修改器、抓包改包、反调试、设备指纹/多账号风控——这些是真实游戏防护的另一大半。</li>
        <li><b>权重/目录人为设定</b>：8 类按游戏安全常见严重度；目录外发现（用户枚举、坏 JSON 500、类型边界）只进卫生/版本改动。</li>
        <li><b>session_key 不是秘密</b>：Web 端签名密钥随登录下发（前端可见）；v1+ 的安全性靠「服务端权威 + 一次性 nonce + 时间窗 + 冷却 + 限速/检测」，不是靠藏密钥——这也是本实验最重要的结论之一。</li>
        <li><b>IRL 自毁要谨慎</b>：v3 的「封禁 + 进度清零」是教学实现；真实线上需误伤评估、申诉/回滚、灰名单 shadow 模式（本实验 v3 的 decoy 响应就是影子封禁思路）。封禁按账号（游客可换号）——真实游戏需绑定设备/账号体系。</li>
        <li><b>Cairn R1 bootstrap 240 s 超时</b>：f001 由 bootstrap_conclude 兜底产出（51.9 s）；R3 用 <code>--bootstrap-timeout 300</code> 后 <b>completed 312.9 s</b>（f001，i001/i002 concluded，143 证据文件）。Cairn local 无沙箱、以本机用户权限运行。</li>
        <li><b>ptai 0 VERIFIED</b>：data_exposure oracle 不认 <code>secret_key</code> 字段——候选要人工/脚本复核。</li>
      </ul>
    </div>
    <div class="card">
      <h2>复现 &amp; 文件索引</h2>
      <pre># 一键：起服务 → smoke → rate → 回归 → 停服务
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/tools/eval_version.py \
  --version v3 --port 8791 --smoke --rate --regressions r1 r2 r3
# 红队重跑（示例）
python3 game-security-lab/tools/run_cairn_round.py --round r1 --app-version v0 --timeout 300
python3 game-security-lab/tools/run_ptai_round.py --round r2 --app-version v1 --timeout 180
python3 game-security-lab/tools/game_attack.py --round r3 --base-url http://127.0.0.1:8791 --out /tmp/ga
# 重建趋势/看板
python3 game-security-lab/rating/build_ratings.py
python3 game-security-lab/tools/build_dashboard.py</pre>
      <table>
        <thead><tr><th>路径</th><th>内容</th></tr></thead>
        <tbody>
          <tr><td class="mono">app/ranch.py · app/versions/ranch_v0..v3.py</td><td>Cloud Ranch 当前版（=v3）+ 四份快照</td></tr>
          <tr><td class="mono">app/smoke.py</td><td>正常功能自检 22 项（v0–v3 全过）</td></tr>
          <tr><td class="mono">rounds/rN/{attack_log.txt, findings.json, red_report.md, blue_fix.md, patch.diff, regression_rN.py, regression.log, red_output/, game_attack/}</td><td>每轮红蓝记录 + 原始证据</td></tr>
          <tr><td class="mono">rating/{rate.py, ratings.json, rating.md, trend.svg, trend.png, build_ratings.py, scores/}</td><td>评分器 + 结果 + 趋势图</td></tr>
          <tr><td class="mono">tools/{eval_version.py, game_attack.py, labkit.py, run_cairn_round.py, run_ptai_round.py, build_dashboard.py, verify_dashboard.js, shoot_game.js, make_gif.py, svg2png.js}</td><td>编排 / 攻击 / 构建 / 自检脚本</td></tr>
          <tr><td class="mono">README.md · index.html · shots/</td><td>报告 · 本看板 · 截图/GIF</td></tr>
          <tr><td class="mono">docs/workflows/ai-security-offense-defense.md</td><td>通用「AI 安全攻防对抗工作流」（可复用到任何项目/游戏）</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</section>
</main>

<script>
(function(){
  var tabs = document.querySelectorAll('#tabs .tab');
  tabs.forEach(function(btn){
    btn.addEventListener('click', function(){
      tabs.forEach(function(b){ b.setAttribute('aria-selected', 'false'); });
      document.querySelectorAll('section.panel').forEach(function(p){ p.classList.remove('active'); });
      btn.setAttribute('aria-selected', 'true');
      var el = document.getElementById('panel-' + btn.dataset.tab);
      if (el) el.classList.add('active');
      window.scrollTo(0, 0);
    });
  });
  var themeBtn = document.getElementById('themeBtn');
  themeBtn.addEventListener('click', function(){
    var root = document.documentElement;
    root.setAttribute('data-theme', root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
  });
})();
</script>
</body>
</html>
"""

html = TEMPLATE.replace("<!--TREND_SVG-->", SVG)
(LAB / "index.html").write_text(html, encoding="utf-8")
print(f"wrote {LAB / 'index.html'} ({len(html)} bytes)")
