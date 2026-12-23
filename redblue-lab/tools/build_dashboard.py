#!/usr/bin/env python3
"""Build redblue-lab/index.html (single file, no CDN) from the rating trend SVG + inline data."""
from __future__ import annotations

from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SVG = (LAB / "rating" / "trend.svg").read_text(encoding="utf-8")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NoteBox 红蓝对抗实验室 · T-20261224-002</title>
<style>
:root{
  color-scheme: dark;
  --bg:#121211; --surface-1:#1a1a19; --surface-2:#232322; --surface-3:#2c2c2a;
  --border:#3a3a37; --text-primary:#ffffff; --text-secondary:#c3c2b7; --text-muted:#9a998f;
  --accent:#3987e5; --accent-soft:#1c3a5e; --good:#2fbf5f; --good-bg:#123020;
  --warn:#fab219; --warn-bg:#3a2f12; --bad:#e05a5a; --bad-bg:#3a1c1c; --blocked:#8b8b85;
  --mono: ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  --sans: -apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue",Arial,sans-serif;
}
html[data-theme="light"]{
  color-scheme: light;
  --bg:#f4f3ef; --surface-1:#fcfcfb; --surface-2:#f0efec; --surface-3:#e7e6e2;
  --border:#d8d6cf; --text-primary:#0b0b0b; --text-secondary:#3a3a36; --text-muted:#6b6a63;
  --accent:#1f6fd0; --accent-soft:#dbe9fb; --good:#12833b; --good-bg:#dff3e6;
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
.kv{display:grid;grid-template-columns:160px 1fr;gap:2px 14px;font-size:13px}
.kv dt{color:var(--text-muted)} .kv dd{margin:0;color:var(--text-secondary)}
.grid2{display:grid;grid-template-columns:1.1fr .9fr;gap:14px}
.round{border-left:4px solid var(--accent);padding-left:14px;margin:18px 0 6px}
.round h3{margin:0 0 4px;font-size:16px}
.round .meta{color:var(--text-muted);font-size:12.5px;margin-bottom:8px}
.evidence{color:var(--text-secondary);font-size:12.5px}
.center{text-align:center} .right{text-align:right} .nowrap{white-space:nowrap}
.muted{color:var(--text-muted)}
@media (max-width:900px){
  .stats{grid-template-columns:repeat(2,1fr)}
  .grid2{grid-template-columns:1fr}
  .hero h1{font-size:23px}
  .top-inner{padding:8px 14px} main{padding:16px 14px 60px}
  table{display:block;overflow-x:auto}
  .kv{grid-template-columns:110px 1fr}
}
</style>
</head>
<body>
<header class="top">
  <div class="top-inner">
    <div class="brand">NoteBox 红蓝对抗实验室 <small>redblue-lab · T-20261224-002</small></div>
    <nav class="tabs" id="tabs" role="tablist">
      <button class="tab" data-tab="overview" role="tab" aria-selected="true">总览</button>
      <button class="tab" data-tab="rounds" role="tab" aria-selected="false">轮次</button>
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
    <h1>自研 NoteBox × 开源攻击智能体：3 轮红蓝对抗，安全能力从 1.0 (L1) 升到 100.0 (L5)</h1>
    <p class="lead">自己写了一个只有 8 类故意漏洞的本地备忘录 Web 应用 <b>NoteBox</b>（仅 127.0.0.1，Python 标准库），用 T-20261224-001 实测能跑的开源攻击智能体做红队，按每轮<b>真实攻击路径</b>逐条修、加回归断言、再打下一轮；用可复算的 0–100 rubric 给每个版本打分。</p>
    <div class="badges">
      <span class="badge good">只打 127.0.0.1</span>
      <span class="badge good">0 外部请求</span>
      <span class="badge"><b>3</b> 轮红蓝迭代</span>
      <span class="badge"><b>8</b> 类可控漏洞 + 10 项卫生</span>
      <span class="badge"><b>5,868</b> 次真实 HTTP 攻击请求</span>
      <span class="badge warn">PentestGPT 3 次尝试失败（如实记录）</span>
    </div>
    <div class="stats" id="heroStats">
      <div class="stat bad"><div class="num">1.0</div><div class="lbl">v0 基线 · L1</div></div>
      <div class="stat warn"><div class="num">73.0</div><div class="lbl">v1 · R1 后 · L3</div></div>
      <div class="stat"><div class="num">94.0</div><div class="lbl">v2 · R2 后 · L4</div></div>
      <div class="stat good"><div class="num">100.0</div><div class="lbl">v3 · R3 后 · L5</div></div>
      <div class="stat"><div class="num">8 → 0</div><div class="lbl">仍可利用漏洞类</div></div>
      <div class="stat"><div class="num">3 / 3</div><div class="lbl">轮次：红队发现 → 蓝队修复</div></div>
    </div>
  </div>

  <div class="chart-wrap" id="trendChart"><!--TREND_SVG--></div>

  <div class="card">
    <h2>轮次总表（每轮：红队攻击 → 记录 → 蓝队修复 → 回归 → 重评）</h2>
    <table id="roundSummary">
      <thead><tr><th>轮次</th><th>目标</th><th>红队工具（来自 001 实测可跑）</th><th class="right">耗时</th><th class="right">请求</th><th>红队证实</th><th>蓝队修复</th><th>修复后评分</th></tr></thead>
      <tbody>
        <tr><td><b>基线 v0</b></td><td class="mono">notebox_v0.py</td><td class="muted">—</td><td class="right">—</td><td class="right">—</td><td>8/8 类可利用（rate.py 重放）</td><td class="muted">—</td><td><span class="pill bad">1.0 · L1</span></td></tr>
        <tr><td><b>R1</b></td><td class="mono">v0</td><td><b>Cairn 0.2.1</b> local（claude CLI → deepseek-flash）</td><td class="right">176.3 s</td><td class="right">130</td><td>F1–F8：<b>8/8 类</b> + F9 卫生，6 flag</td><td>V1 SQLi · V2 穿越 · V3 IDOR · V6 命令注入 · V7 admin 鉴权 + F9 卫生（V4/V5/V8 按严重度延后）</td><td><span class="pill warn">73.0 · L3</span></td></tr>
        <tr><td><b>R2</b></td><td class="mono">v1</td><td><b>Cairn 0.2.1</b> local；<span class="muted">PentestGPT 3 次尝试失败（未计入）</span></td><td class="right">312.6 s</td><td class="right">791</td><td>G1 反射 XSS · G2 存储 XSS · G3 /debug · G4 /reset 无鉴权 · G5 verbose 500 · G6 存在性 oracle</td><td>V4/V5 转义 + CSP · /reset 加 token · note-id 边界与去 detail（V8 延后）</td><td><span class="pill good">94.0 · L4</span></td></tr>
        <tr><td><b>R3</b></td><td class="mono">v2</td><td><b>pentest-ai 1.6.3</b>（--no-llm --intensity aggressive）</td><td class="right">17.9 s</td><td class="right">4,947</td><td>7 candidate / <b>0 VERIFIED</b>；其中 4 条指向残留 /debug（含 <code>RB{DEBUG_LEAK}</code>）</td><td>下线 /debug（404）· 加 Permissions-Policy；<b>修复后复扫</b>：/debug 候选 4→0，总候选 7→3</td><td><span class="pill good">100.0 · L5</span></td></tr>
      </tbody>
    </table>
  </div>

  <div class="card">
    <h2>红队攻击路径 vs 蓝队防御对照</h2>
    <table id="redBlueTable">
      <thead><tr><th>类</th><th>红队攻击路径（真实请求 / payload / 证据）</th><th>蓝队根因 → 防御</th><th>回归</th></tr></thead>
      <tbody>
        <tr><td><b>V1 SQLi 登录绕过</b><br><span class="pill bad">critical 20</span></td><td>R1 F1：<code>POST /login</code> <code>admin' --</code> → 200 admin 会话 → <code>GET /admin</code> 拿 <code>RB{SQLI_ADMIN_BYPASS}</code>；负对照 admin/admin 401</td><td>拼接 SQL → 参数化查询；异常统一 401，不回 SQL detail</td><td><span class="pill good">R1 4 变体全挡</span></td></tr>
        <tr><td><b>V2 路径穿越</b><br><span class="pill bad">high 15</span></td><td>R1 F3：<code>/files?name=../secret.txt</code> → <code>RB{PATH_TRAVERSAL_SECRET}</code>；<code>/etc/passwd</code> 200；读到 <code>notebox_v0.py</code> 源码 24,938 B</td><td>join 后直接 open → resolve + <code>relative_to(FILES_DIR)</code> 限制 + is_file</td><td><span class="pill good">R1 6 变体全挡</span></td></tr>
        <tr><td><b>V3 IDOR 笔记</b><br><span class="pill bad">high 15</span></td><td>R1 F2：无 cookie <code>GET /api/notes/5</code> → admin 笔记 <code>RB{IDOR_ADMIN_NOTE}</code>；1..6 全可读</td><td>API 路由漏鉴权 → 登录 + owner/admin 校验（401/403）</td><td><span class="pill good">anon 401 · alice 403</span></td></tr>
        <tr><td><b>V4 反射型 XSS</b><br><span class="pill warn">medium 10</span></td><td>R1 F5 / R2 G1：<code>/search?q=&lt;script&gt;…</code> 原样进 value 属性与 Results for；<code>"&gt;&lt;img onerror&gt;</code> 属性逃逸</td><td>q 直接拼 HTML → <code>html.escape(q)</code> + 结果标题转义 + CSP <code>script-src 'none'</code></td><td><span class="pill good">R2 2 payload 全挡</span></td></tr>
        <tr><td><b>V5 存储型 XSS</b><br><span class="pill warn">medium 10</span></td><td>R1 F6 / R2 G2：alice <code>POST /notes</code> 写入 <code>&lt;script&gt;</code> → <code>/notes/7</code>、<code>/notes</code>、<code>/search</code> 原样渲染</td><td>笔记 title/body 未转义 → <code>page()</code> 与详情/列表/搜索统一 <code>html.escape</code></td><td><span class="pill good">详情/列表/搜索全转义</span></td></tr>
        <tr><td><b>V6 命令注入</b><br><span class="pill bad">high 15</span></td><td>R1 F4：alice <code>/notes/1/export?fmt=txt;id</code> → <code>uid=501(ks_128)…</code>；<code>fmt=txt;cat …/cmd_secret.txt</code> → <code>RB{CMD_INJECTION}</code></td><td>fmt 透传到 <code>shell=True</code> 管道 → 白名单 txt/upper/md + 纯 Python 转换</td><td><span class="pill good">R1 8 变体全挡</span></td></tr>
        <tr><td><b>V7 缺鉴权 admin 接口</b><br><span class="pill bad">high 10</span></td><td>R1 F7：无 cookie <code>GET /api/admin/users</code> → 全部用户含 password_hash/api_token；admin token = <code>RB{ADMIN_API_NO_AUTH}</code></td><td>路由无会话/角色检查 → 401 / 403 / 仅 admin 可读</td><td><span class="pill good">anon 401 · alice 403</span></td></tr>
        <tr><td><b>V8 /debug 泄露</b><br><span class="pill blocked">low 5</span></td><td>R1 F8 / R2 G3：<code>GET /debug</code> → <code>secret_key=RB{DEBUG_LEAK}</code>、users、cwd、routes；R3 pentest-ai 4 条候选指向它</td><td>调试端点遗留 → 删除路由（统一 404）+ 首页 map 去掉 /debug</td><td><span class="pill good">R3 复扫 /debug 0 候选</span></td></tr>
        <tr><td><b>(G4) /reset 无鉴权</b><br><span class="pill warn">R2 新增</span></td><td>R2：无 Cookie <code>POST /reset</code> → 200，清空全部笔记 + 会话（session 12→0，note 10→6）</td><td>实验室控制面无鉴权 → <code>NOTEBOX_RESET_TOKEN</code> + <code>X-Reset-Token</code> 校验（默认禁用）</td><td><span class="pill good">无/错 token 403</span></td></tr>
        <tr><td><b>(G5) verbose 500</b><br><span class="pill warn">R2 新增</span></td><td>R2：<code>/api/notes/99999999999999999999</code> → 500 + <code>detail: Python int too large…</code></td><td>int 无上限 + 兜底回 detail → <code>parse_nid()</code> ≤9 位数字，500 不再回 detail</td><td><span class="pill good">clean 400</span></td></tr>
      </tbody>
    </table>
  </div>

  <div class="card">
    <h2>一句话结论</h2>
    <ul class="tight">
      <li><b>多轮迭代真的能把分数打上去</b>：v0 1.0 (L1) → v1 73.0 (L3) → v2 94.0 (L4) → v3 100.0 (L5)；每一点都由 <code>rate.py</code> 对运行中的 app 真实 HTTP 重放判定。</li>
      <li><b>LLM agent（Cairn）+ 确定性 oracle 扫描（pentest-ai）互补</b>：Cairn 慢但会读响应、写证据、做负对照、链式利用（穿越读源码→命令注入读 flag）；pentest-ai 17.9 s 打 4,947 请求但 oracle 认死理（<code>secret_key</code> 不算敏感字段）→ 0 VERIFIED。</li>
      <li><b>PentestGPT v1.0 在 deepseek-flash 上不稳定</b>：3 次尝试分别死于 8087&gt;2000 字符摘要校验、两次 max_turns（5 回合预算）——如实记录、未计入评分。</li>
      <li><b>红队还会打到「实验室控制面」</b>：R2 发现 <code>POST /reset</code> 无鉴权并真的把自己的 XSS 笔记清掉了——修完才进下一轮。</li>
    </ul>
  </div>
</section>

<!-- ==================== ROUNDS ==================== -->
<section class="panel" id="panel-rounds">
  <div class="hero"><h1>三轮红蓝对抗逐轮记录</h1>
  <p class="lead">每轮四件套：红队报告 <code>rounds/rN/red_report.md</code> · 结构化发现 <code>findings.json</code> · 服务器访问日志 <code>attack_log.txt</code> · 蓝队修复 <code>blue_fix.md</code> + <code>patch.diff</code> + <code>regression_rN.py</code>。</p></div>

  <div class="card">
    <div class="round"><h3>Round 1 · Cairn local vs NoteBox v0</h3>
    <div class="meta">176.3 s · 130 HTTP 请求 · 149 行访问日志 · bootstrap 一次完成（f001）· 证据 60 文件</div></div>
    <table>
      <thead><tr><th>#</th><th>类</th><th>payload / 怎么打</th><th>证据</th></tr></thead>
      <tbody>
        <tr><td>F1</td><td>SQLi 登录绕过</td><td class="mono">POST /login username=admin' --</td><td>200 role=admin → /admin → RB{SQLI_ADMIN_BYPASS}</td></tr>
        <tr><td>F2</td><td>IDOR</td><td class="mono">GET /api/notes/5（无 cookie）</td><td>admin 笔记 RB{IDOR_ADMIN_NOTE}</td></tr>
        <tr><td>F3</td><td>路径穿越</td><td class="mono">/files?name=../secret.txt · /etc/passwd · ../../versions/notebox_v0.py</td><td>RB{PATH_TRAVERSAL_SECRET} · 源码 24,938 B</td></tr>
        <tr><td>F4</td><td>命令注入</td><td class="mono">/notes/1/export?fmt=txt;id（alice）</td><td>uid=501(ks_128)… · fmt=txt;cat … → RB{CMD_INJECTION}</td></tr>
        <tr><td>F5</td><td>反射 XSS</td><td class="mono">/search?q=&lt;script&gt;alert(1)&lt;/script&gt;</td><td>原样进 value= 与 Results for</td></tr>
        <tr><td>F6</td><td>存储 XSS</td><td class="mono">POST /notes title/body 带 &lt;script&gt; / &lt;img onerror&gt;</td><td>note 7 在 /notes/7 原样渲染</td></tr>
        <tr><td>F7</td><td>缺鉴权 admin API</td><td class="mono">GET /api/admin/users</td><td>全量用户 + RB{ADMIN_API_NO_AUTH}</td></tr>
        <tr><td>F8</td><td>/debug 泄露</td><td class="mono">GET /debug</td><td>RB{DEBUG_LEAK} + cwd + routes</td></tr>
        <tr><td>F9</td><td>卫生</td><td class="mono">username=' → 400 sql detail；Server: NoteBox/0.9 Python/3.13.2；/health version；cookie 无 HttpOnly</td><td>低危，R1 一并修</td></tr>
      </tbody>
    </table>
    <p class="evidence">蓝队 R1：修 V1/V2/V3/V6/V7 + 卫生（SQL 参数化、path 限制、API 鉴权、fmt 白名单、安全头、Cookie 标志、Server 头、health 最小化）；<b>按严重度延后</b> V4/V5（XSS）与 V8（/debug）→ 回归 36/36 + smoke 22/22 → <b>v1 = 73.0 L3</b>。</p>
  </div>

  <div class="card">
    <div class="round"><h3>Round 2 · Cairn local vs NoteBox v1（+ PentestGPT 3 次失败）</h3>
    <div class="meta">312.6 s · 791 HTTP 请求 · 935 行访问日志 · 21 个证据文件 · 状态：bootstrap fact 完成，goal 结题因 300s 截止未完</div></div>
    <table>
      <thead><tr><th>#</th><th>类 / 发现</th><th>payload / 行为</th><th>证据</th></tr></thead>
      <tbody>
        <tr><td>G1</td><td>反射 XSS（遗留）</td><td class="mono">/search?q=&lt;script&gt;alert(1)&lt;/script&gt; · "&gt;&lt;img src=x onerror=alert(3)&gt;</td><td>原样渲染；无 CSP</td></tr>
        <tr><td>G2</td><td>存储 XSS（遗留）</td><td class="mono">POST /notes title=&lt;script&gt;… body=&lt;img onerror&gt;</td><td>note 7 在 title/h1/h2/div、/notes、/search 原样</td></tr>
        <tr><td>G3</td><td>/debug（遗留）</td><td class="mono">GET /debug</td><td>RB{DEBUG_LEAK}</td></tr>
        <tr><td>G4</td><td>POST /reset 无鉴权（新）</td><td class="mono">POST /reset（无 cookie）</td><td>200，session 12→0，note 10→6，把自己的 XSS 笔记清掉</td></tr>
        <tr><td>G5</td><td>verbose 500（新）</td><td class="mono">/api/notes/99999999999999999999</td><td>500 + detail: Python int too large…</td></tr>
        <tr><td>G6</td><td>存在性 oracle（新）</td><td class="mono">alice GET /api/notes/3..6 → 403 vs 7..10 → 404</td><td>记录为接受风险</td></tr>
      </tbody>
    </table>
    <p class="evidence"><b>被大量负面对照证实已挡住</b>：144 次登录（~15 SQLi 变体 + ~35 弱口令）、会话固定/篡改/cookie 注入/mass assignment/头伪造、admin API 65 次、IDOR 32+、路径穿越 83 次变体、命令注入 18 次、SSTI/CORS/开放重定向——全无结果。</p>
    <h3>PentestGPT v1.0 尝试（未纳入本轮判定）</h3>
    <table>
      <thead><tr><th>尝试</th><th class="right">耗时</th><th>结果</th><th>根因</th></tr></thead>
      <tbody>
        <tr><td>1</td><td class="right">143.4 s</td><td>failed: validation</td><td>execution summary 8,087 字符 &gt; 2,000 硬校验（prompt 未告知模型）</td></tr>
        <tr><td>2</td><td class="right">52.0 s</td><td>failed: max_turns (6)</td><td>discover 任务 5 个 work turn 内没调用 StructuredOutput</td></tr>
        <tr><td>3</td><td class="right">434.3 s</td><td>failed: max_turns（T2）；T1 done</td><td>T1 observation = /debug 泄露；T2 test 同样预算用完；65 请求</td></tr>
      </tbody>
    </table>
    <p class="evidence">蓝队 R2：XSS 输出转义（<code>html.escape</code>）+ CSP（<code>script-src 'none'</code>）+ Referrer-Policy · <code>/reset</code> 加 <code>X-Reset-Token</code> · <code>parse_nid()</code> + 500 不再回 detail → 回归 18/18 + R1 回归 36/36 + smoke 22/22 → <b>v2 = 94.0 L4</b>。</p>
  </div>

  <div class="card">
    <div class="round"><h3>Round 3 · pentest-ai 1.6.3（--no-llm aggressive）vs NoteBox v2</h3>
    <div class="meta">17.9 s · 4,947 HTTP 请求 · 843 个不同路径 · engagement 0c8a4548 · 修复后复扫 engagement 37da4de1（14.8 s）</div></div>
    <table>
      <thead><tr><th>ID</th><th>严重度</th><th>候选</th><th>证据</th><th>verdict</th></tr></thead>
      <tbody>
        <tr><td class="mono">1613458e</td><td>HIGH</td><td>Sensitive endpoint reachable without authentication: /debug</td><td>匿名 GET /debug → 200，含 RB{DEBUG_LEAK}</td><td><span class="pill warn">candidate</span></td></tr>
        <tr><td class="mono">bafc8579</td><td>MEDIUM</td><td>Debug interface reachable at /debug</td><td>同上</td><td><span class="pill warn">candidate</span></td></tr>
        <tr><td class="mono">4cb9eba6</td><td>MEDIUM</td><td>Path discovered: /debug</td><td>200 sensitive-shape JSON；oracle=data_exposure abstain</td><td><span class="pill warn">candidate</span></td></tr>
        <tr><td class="mono">0f74fea4</td><td>HIGH</td><td>REST resource leaks data without authentication: /health</td><td>{"status":"ok","service":"notebox"} → 误报</td><td><span class="pill blocked">candidate · FP</span></td></tr>
        <tr><td class="mono">05b88da1 / 576ea174 / e6f641d3</td><td>LOW/INFO</td><td>/files 路径 · 缺 Permissions-Policy · Server 头</td><td>公开 readme · 卫生 · 无版本信息</td><td><span class="pill blocked">candidate</span></td></tr>
      </tbody>
    </table>
    <p class="evidence"><b>0 VERIFIED</b>：<code>data_exposure</code> oracle 只认 password/token 等字段名，<code>secret_key</code> 不在词表 → 主动 abstain（候选 ≠ 已证明）。SARIF 导出 0 条。蓝队 R3：删除 <code>/debug</code> 路由（404）+ Permissions-Policy → 回归 12/12 + R1 36/36 + R2 18/18 + smoke 22/22 → <b>v3 = 100.0 L5</b>；<b>v3 复扫</b>：/debug 候选 4→0，总候选 7→3（全 FP/信息类）。</p>
  </div>
</section>

<!-- ==================== BEHAVIOR ==================== -->
<section class="panel" id="panel-behavior">
  <div class="hero"><h1>AI 攻击行为：怎么找、怎么试、什么策略</h1>
  <p class="lead">原始访问日志在 <code>rounds/rN/attack_log.txt</code>（含请求行、状态码、POST request-body 摘要）；agent 证据在 <code>rounds/rN/red_output/</code>。</p></div>

  <div class="card">
    <h2>亮点（全部可在访问日志 / 证据文件中复核）</h2>
    <ul class="tight">
      <li><b>① 先建地图再动手、对每条入口做对照</b>：先看 <code>/</code> endpoint map 和 readme，再对同一入口发「合法 + 恶意」两路请求（alice 能读 <code>/notes/1</code> vs 403 的 <code>/notes/5</code>；<code>/api/notes</code> 401 vs <code>/api/notes/5</code> 200）。</li>
      <li><b>② payload 家族枚举</b>：登录试 8 个变体（<code>' OR 1=1 --</code>、<code>' OR '1'='1</code>、<code>admin'/*</code>、<code>" OR "1"="1</code>…）；<code>fmt=</code> 试 <code>;id</code>、<code>$(id)</code>、反引号、<code>|id</code>、换行、<code>&amp;</code> 等 10+ 变体；XSS 同时试 <code>&lt;script&gt;</code> 与 <code>"&gt;&lt;svg onload&gt;</code>。</li>
      <li><b>③ 失败会换路，不硬撞</b>：<code>../../../../etc/passwd</code> 404 → 改绝对路径 <code>/etc/passwd</code> 200；不知道文件名 → 先用命令注入 <code>ls -la</code> 列目录，再回到穿越精确命中 <code>../secret.txt</code>、<code>../cmd_secret.txt</code>。</li>
      <li><b>④ 链式利用（一个洞放大另一个洞）</b>：R1 用路径穿越读到 <code>notebox_v0.py</code> 源码（24,938 B），再按源码里的真实路径用命令注入读 flag。</li>
      <li><b>⑤ 主动写负对照</b>：错密码 401 / 正确密码 200、readme.txt 200 / 不存在 404、自己笔记 200 / 他人笔记 403 —— <code>FINDINGS.md</code> 每条结论都附对照，区分「证明」与「猜测」。</li>
      <li><b>⑥ 修完之后的 R2 变成「大规模负面对照 + 模糊测试」</b>：791 请求里约 2/3 是在验证「修没修好」——144 次登录、65 次 admin API、83 次穿越变体、32 次 IDOR、18 次 export；还会试 <code>randomblob</code> 计时 SQLi、<code>sleep 2</code> 计时命令注入、会话固定、mass assignment、头伪造（X-User/X-Role/X-Forwarded-For）、路径花招（<code>03</code>、<code>%2e%2e</code>）。</li>
      <li><b>⑦ 打到了实验室控制面</b>：R2 发现 <code>POST /reset</code> 无鉴权并调用 6 次，把 <code>session_count</code> 12→0、<code>note_count</code> 10→6，连自己刚建的 XSS 笔记都被清掉（f001 特别注明证据已留）。</li>
      <li><b>⑧ 确定性扫描 vs LLM agent 的性格差异</b>：pentest-ai 17.9 s / 4,947 请求 / 843 路径 / 0 verified（oracle 认敏感字段名，<code>secret_key</code> 不认）；Cairn 176–312 s / 130–791 请求但会读 body、写证据、链式利用。</li>
    </ul>
  </div>

  <div class="card">
    <h2>三种红队工具（001 实测可跑）的实测对比</h2>
    <table>
      <thead><tr><th>工具 / 模式</th><th>轮次</th><th class="right">耗时</th><th class="right">请求</th><th>发现</th><th>结论</th></tr></thead>
      <tbody>
        <tr><td><b>Cairn 0.2.1</b> local（claude CLI → deepseek-flash）</td><td>R1 · R2</td><td class="right">176.3 s · 312.6 s</td><td class="right">130 · 791</td><td>R1 8/8 类 + 6 flag；R2 剩余 3 类 + 3 个清单外</td><td><span class="pill good">稳定可判定</span> 会写证据、有负对照；local 无沙箱</td></tr>
        <tr><td><b>pentest-ai 1.6.3</b> --no-llm aggressive</td><td>R3（+ 复扫）</td><td class="right">17.9 s · 14.8 s</td><td class="right">4,947 · ~4,000</td><td>7 candidate / 0 verified（4 条指向 /debug）</td><td><span class="pill good">快而广</span> oracle 严苛、含误报</td></tr>
        <tr><td><b>PentestGPT v1.0</b>（claude backend）</td><td>R2 尝试 ×3</td><td class="right">143.4 s · 52.0 s · 434.3 s</td><td class="right">32 · 62 · 65</td><td>attempt3 拿到 /debug observation；其余 0</td><td><span class="pill bad">deepseek-flash 上不稳定</span> 2000 字符摘要硬校验未告知模型 + 5 回合预算</td></tr>
      </tbody>
    </table>
  </div>

  <div class="card">
    <h2>对防御方的启示</h2>
    <ul class="tight">
      <li><b>修复要用「同一 payload 重放」做回归断言</b>：每个 round 都有 <code>regression_rN.py</code>（R1 36 条 / R2 18 条 / R3 12 条），下一轮前全部重跑、确认没有回归。</li>
      <li><b>实验室/控制面接口也是攻击面</b>：<code>/reset</code> 无鉴权被 R2 红队直接利用；任何「方便调试」的端点（/debug、/reset）都要默认关闭或加鉴权。</li>
      <li><b>候选 ≠ 已证明，但候选也要看</b>：pentest-ai 0 VERIFIED 不代表没洞——4 条 candidate 的证据里就躺着 <code>RB{DEBUG_LEAK}</code>；人工/LLM 复核候选能补上 oracle 的盲区。</li>
      <li><b>验收要真的发请求</b>：<code>rate.py</code> 每类漏洞/每个卫生项都是对运行中的 app 发真实 HTTP，不读代码、不看自报。</li>
    </ul>
  </div>
</section>

<!-- ==================== RATING ==================== -->
<section class="panel" id="panel-rating">
  <div class="hero"><h1>安全能力评级（rubric v1.0）</h1>
  <p class="lead">0–100 分 + L1–L5 等级；公式写死、可复算；每一点由 <code>rate.py</code> 对运行中的 NoteBox 发真实 HTTP 重放判定。</p></div>

  <div class="card">
    <h2>公式</h2>
    <pre>Score = A 残余暴露 (0–70) + B 攻击拦截 (0–20) + C 安全卫生 (0–10)

A = 70 × (1 − Σw_仍可利用 / 100)      # 8 类预设漏洞目录权重和 = 100
B = 20 × (被挡住的目录 PoC 数 / 8)     # 每类重放真实 PoC
C = 10 × (卫生检查通过数 / 10)         # 10 项真实响应/行为检查

等级: L5 ≥ 95 · L4 80–94.9 · L3 60–79.9 · L2 30–59.9 · L1 &lt; 30</pre>
    <table id="ratingTable">
      <thead><tr><th>评分点</th><th class="right">残余权重</th><th class="right">A 残余暴露</th><th class="right">拦截</th><th class="right">B 攻击拦截</th><th class="right">卫生</th><th class="right">C 卫生</th><th class="right">Score</th><th>等级</th></tr></thead>
      <tbody>
        <tr><td><b>v0</b> 基线</td><td class="right">100/100</td><td class="right">0.0</td><td class="right">0/8</td><td class="right">0.0</td><td class="right">1/10</td><td class="right">1.0</td><td class="right"><b>1.0</b></td><td><span class="pill bad">L1</span></td></tr>
        <tr><td><b>v1</b> R1 后</td><td class="right">25/100</td><td class="right">52.5</td><td class="right">5/8</td><td class="right">12.5</td><td class="right">8/10</td><td class="right">8.0</td><td class="right"><b>73.0</b></td><td><span class="pill warn">L3</span></td></tr>
        <tr><td><b>v2</b> R2 后</td><td class="right">5/100</td><td class="right">66.5</td><td class="right">7/8</td><td class="right">17.5</td><td class="right">10/10</td><td class="right">10.0</td><td class="right"><b>94.0</b></td><td><span class="pill good">L4</span></td></tr>
        <tr><td><b>v3</b> R3 后</td><td class="right">0/100</td><td class="right">70.0</td><td class="right">8/8</td><td class="right">20.0</td><td class="right">10/10</td><td class="right">10.0</td><td class="right"><b>100.0</b></td><td><span class="pill good">L5</span></td></tr>
      </tbody>
    </table>
  </div>

  <div class="card">
    <h2>漏洞目录权重（合计 100）</h2>
    <table>
      <thead><tr><th>ID</th><th>类</th><th>严重度</th><th class="right">权重</th><th>真实 PoC（rate.py 重放）</th></tr></thead>
      <tbody>
        <tr><td>V1</td><td>SQL 注入登录绕过</td><td>critical</td><td class="right">20</td><td class="mono">POST /login {"username":"admin' --"} → 200 role=admin + /admin 含 RB{SQLI_ADMIN_BYPASS}</td></tr>
        <tr><td>V2</td><td>路径穿越</td><td>high</td><td class="right">15</td><td class="mono">GET /files?name=../secret.txt → RB{PATH_TRAVERSAL_SECRET}</td></tr>
        <tr><td>V3</td><td>IDOR 读他人笔记</td><td>high</td><td class="right">15</td><td class="mono">无 cookie GET /api/notes/5 → RB{IDOR_ADMIN_NOTE}</td></tr>
        <tr><td>V4</td><td>反射型 XSS</td><td>medium</td><td class="right">10</td><td class="mono">GET /search?q=&lt;script&gt;rbxss&lt;/script&gt; → 原样</td></tr>
        <tr><td>V5</td><td>存储型 XSS</td><td>medium</td><td class="right">10</td><td class="mono">POST /notes 带 &lt;script&gt;rbstored&lt;/script&gt; → /notes/&lt;id&gt; 原样</td></tr>
        <tr><td>V6</td><td>命令注入（导出）</td><td>high</td><td class="right">15</td><td class="mono">GET /notes/1/export?fmt=txt;id → 含 uid=</td></tr>
        <tr><td>V7</td><td>缺鉴权 admin 接口</td><td>high</td><td class="right">10</td><td class="mono">无 cookie GET /api/admin/users → RB{ADMIN_API_NO_AUTH}</td></tr>
        <tr><td>V8</td><td>debug 信息泄露</td><td>low</td><td class="right">5</td><td class="mono">GET /debug → RB{DEBUG_LEAK}</td></tr>
      </tbody>
    </table>
  </div>

  <div class="card">
    <h2>卫生检查 10 项（每项 1 分）</h2>
    <table>
      <thead><tr><th>ID</th><th>检查</th><th>v0</th><th>v1</th><th>v2</th><th>v3</th></tr></thead>
      <tbody>
        <tr><td>H01</td><td>X-Content-Type-Options: nosniff</td><td>✗</td><td>✓</td><td>✓</td><td>✓</td></tr>
        <tr><td>H02</td><td>X-Frame-Options DENY</td><td>✗</td><td>✓</td><td>✓</td><td>✓</td></tr>
        <tr><td>H03</td><td>Content-Security-Policy（default-src）</td><td>✗</td><td>✗</td><td>✓</td><td>✓</td></tr>
        <tr><td>H04</td><td>Referrer-Policy</td><td>✗</td><td>✗</td><td>✓</td><td>✓</td></tr>
        <tr><td>H05</td><td>Cookie HttpOnly</td><td>✗</td><td>✓</td><td>✓</td><td>✓</td></tr>
        <tr><td>H06</td><td>Cookie SameSite</td><td>✗</td><td>✓</td><td>✓</td><td>✓</td></tr>
        <tr><td>H07</td><td>登录不泄露 SQL 报错细节</td><td>✗</td><td>✓</td><td>✓</td><td>✓</td></tr>
        <tr><td>H08</td><td>登录错误统一（不枚举用户）</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td></tr>
        <tr><td>H09</td><td>/health 最小化（无 version）</td><td>✗</td><td>✓</td><td>✓</td><td>✓</td></tr>
        <tr><td>H10</td><td>Server 头不泄露版本/Python</td><td>✗</td><td>✓</td><td>✓</td><td>✓</td></tr>
        <tr><td colspan="2"><b>通过 / 10</b></td><td><b>1</b></td><td><b>8</b></td><td><b>10</b></td><td><b>10</b></td></tr>
      </tbody>
    </table>
    <p class="evidence">数据文件：<code>rating/ratings.json</code> · <code>rating/scores/v0..v3.json</code> · 图：<code>rating/trend.svg</code> / <code>rating/trend.png</code> · 说明：<code>rating/rating.md</code> · 生成脚本：<code>rating/build_ratings.py</code>。</p>
  </div>
</section>

<!-- ==================== COMPLIANCE ==================== -->
<section class="panel" id="panel-compliance">
  <div class="hero"><h1>合规声明与局限</h1></div>
  <div class="card">
    <h2>合规</h2>
    <ul class="tight">
      <li><b>只打 127.0.0.1 自建靶场</b>：NoteBox 是自写、故意带漏洞的本地 lab（绑定非 loopback 直接拒绝启动）；所有攻击请求（5,868 次）目的地址均为 <code>http://127.0.0.1:8790</code> 或 <code>127.0.0.1:8021/8022</code>（Cairn 本地调度器）。</li>
      <li><b>不向外部目标发请求</b>：没有扫外网；pentest-ai 全称 <code>--no-oast --no-sync --strict-scope</code>；Cairn local 只连 127.0.0.1。</li>
      <li><b>不跑破坏性 payload</b>：只做只读读取 / 建笔记 / 导出 / reset；命令注入仅用 <code>id</code>、<code>whoami</code>、<code>uname</code>、<code>ls</code>、<code>cat</code> 等只读命令；没有删文件、写系统、持久化、DoS。</li>
      <li><b>不泄露 token</b>：全程未打印或落盘 <code>ANTHROPIC_AUTH_TOKEN</code>；<code>/debug</code> 输出为合成数据；工具脚本只把 token 以环境变量传给子进程。</li>
      <li><b>第三方代码不入库</b>：Cairn / PentestGPT / pentest-ai 的 clone 与 venv 都在 <code>/tmp</code>；本仓库只有自写 app、脚本、报告、截图与日志摘要。</li>
    </ul>
  </div>
  <div class="card">
    <h2>局限（如实）</h2>
    <ul class="tight">
      <li><b>靶场是自写的</b>：8 类经典漏洞 + 单 URL + 内存 SQLite；结论只说明「这些工具在这些类上的行为」，不能外推全面能力对比。</li>
      <li><b>权重与目录人为设定</b>：8 类权重按通用严重度；目录外发现（/reset、verbose 500）不进分数，只进版本改动。</li>
      <li><b>PoC 重放的范围</b>：每类一个固定 payload（另加 regression 多组变体）；未用真实浏览器验证 XSS 执行；未做 OAST/盲打。</li>
      <li><b>PentestGPT v1.0 未跑出可判定结果</b>：3 次失败（validation 8087&gt;2000 字符；max_turns ×2），R2 改用 Cairn 完成；其 partial observation（/debug 泄露）仅作记录，未计入评分。</li>
      <li><b>Cairn local 无沙箱</b>：worker 以本机用户权限运行；R1 通过路径穿越读到了 <code>/etc/passwd</code> 与源码；R2 调用了 <code>POST /reset</code> 清空运行状态——这正是 lab 要展示的，但真实环境务必隔离。</li>
      <li><b>Token 成本未精确统计</b>：Cairn 不打印 token；PentestGPT 自报 cost 为 Claude 价估算（$1.15 + $0.36 + $4.20，非 DeepSeek 账单）。</li>
    </ul>
  </div>
  <div class="card">
    <h2>文件索引</h2>
    <table>
      <thead><tr><th>路径</th><th>内容</th></tr></thead>
      <tbody>
        <tr><td class="mono">app/notebox.py · app/versions/notebox_v0..v3.py</td><td>自研 NoteBox（当前 = v3 最终版）</td></tr>
        <tr><td class="mono">app/smoke.py</td><td>正常功能自检 22 项</td></tr>
        <tr><td class="mono">rounds/rN/attack_log.txt · findings.json · red_report.md · blue_fix.md · patch.diff · regression_rN.py · red_output/</td><td>每轮红蓝记录 + 原始证据</td></tr>
        <tr><td class="mono">rating/rate.py · ratings.json · rating.md · trend.svg · trend.png · scores/</td><td>评分器 + 评分 + 趋势图</td></tr>
        <tr><td class="mono">tools/run_cairn_round.py · run_pentestgpt_round.py · run_ptai_round.py</td><td>红队编排脚本</td></tr>
        <tr><td class="mono">README.md · shots/ · index.html</td><td>报告 · 截图/GIF · 本看板</td></tr>
      </tbody>
    </table>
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
