#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成每日复盘 HTML（浅色主题，涨红跌绿）"""
import json, os, html

OUT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(OUT, 'site')
os.makedirs(SITE, exist_ok=True)

S = json.load(open(os.path.join(OUT, 'data_stocks.json')))
M = json.load(open(os.path.join(OUT, 'data_market.json')))
N = json.load(open(os.path.join(OUT, 'news.json')))

SRC = {s['id']: s for s in N['sources']}
DT = S['trade_dt']
DTF = f"{DT[:4]}-{DT[4:6]}-{DT[6:]}"
e = lambda x: html.escape(str(x if x is not None else '—'))


def cls(v):
    """涨红跌绿"""
    if v is None: return 'flat'
    return 'up' if v > 0 else ('down' if v < 0 else 'flat')


def pct(v, d=2):
    if v is None: return '—'
    return f"{v:+.{d}f}%"


def num(v, d=2):
    if v is None: return '—'
    return f"{v:,.{d}f}"


def links(ids):
    if not ids: return '<span class="nosrc">无直接对应新闻</span>'
    return ' '.join(
        f'<a class="src" href="{e(SRC[i]["url"])}" target="_blank" rel="noopener" '
        f'title="{e(SRC[i]["title"])}">{e(SRC[i]["media"])}↗</a>'
        for i in ids if i in SRC)


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#f5f6f8;color:#1a1d23;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:0 0 60px}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}
header{background:linear-gradient(135deg,#fff 0%,#eef2f7 100%);border-bottom:1px solid #dfe3e8;padding:32px 0 26px;margin-bottom:24px}
h1{font-size:26px;font-weight:700;letter-spacing:-.3px}
.sub{color:#6b7280;font-size:13px;margin-top:8px}
h2{font-size:19px;margin:34px 0 14px;padding-left:11px;border-left:4px solid #c9302c;font-weight:650}
h3{font-size:15px;margin:20px 0 10px;color:#374151;font-weight:650}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:18px;margin-bottom:16px;box-shadow:0 1px 3px rgba(0,0,0,.04)}
table{width:100%;border-collapse:collapse;font-size:13px}
th{background:#f3f4f6;color:#4b5563;font-weight:600;text-align:right;padding:9px 8px;border-bottom:2px solid #e5e7eb;white-space:nowrap;font-size:12px}
th:nth-child(-n+3),td:nth-child(-n+3){text-align:left}
td{padding:8px;border-bottom:1px solid #f1f2f4;text-align:right;white-space:nowrap}
tr:hover td{background:#fafbfc}
.up{color:#c0392b;font-weight:600}
.down{color:#18874a;font-weight:600}
.flat{color:#6b7280}
.rk{color:#9ca3af;font-size:12px;width:30px}
.nm{font-weight:600}
.cd{color:#9ca3af;font-size:11.5px;font-family:ui-monospace,Menlo,monospace}
.tag{display:inline-block;background:#eef2f7;color:#4b5563;border-radius:4px;padding:1px 7px;font-size:11.5px;margin-left:4px}
.src{display:inline-block;background:#fef2f2;color:#b91c1c;border:1px solid #fecaca;border-radius:4px;padding:1px 7px;font-size:11.5px;text-decoration:none;margin:2px 3px 2px 0}
.src:hover{background:#c0392b;color:#fff;border-color:#c0392b}
.nosrc{color:#9ca3af;font-size:11.5px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.kpi{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:15px}
.kpi .lb{color:#6b7280;font-size:12px;margin-bottom:6px}
.kpi .vl{font-size:23px;font-weight:700;letter-spacing:-.5px}
.kpi .ex{color:#9ca3af;font-size:11.5px;margin-top:5px}
.dyn{border-left:3px solid #e5e7eb;padding:11px 0 11px 14px;margin-bottom:13px}
.dyn .t{font-weight:650;margin-bottom:5px;font-size:14.5px}
.dyn .d{color:#4b5563;font-size:13px;margin-bottom:7px}
.bar{height:7px;background:#eef2f7;border-radius:4px;overflow:hidden;min-width:60px;display:inline-block;vertical-align:middle;width:70px}
.bar i{display:block;height:100%;border-radius:4px}
.note{background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:13px;font-size:13px;color:#78350f;margin-bottom:16px}
.crowd{font-weight:700}
.c-hi{color:#c0392b}.c-mid{color:#d97706}.c-lo{color:#18874a}
footer{color:#9ca3af;font-size:12px;text-align:center;margin-top:40px;padding-top:20px;border-top:1px solid #e5e7eb}
.tabs{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:15px}
.tab{background:#fff;border:1px solid #dfe3e8;border-radius:20px;padding:6px 16px;cursor:pointer;font-size:13px;font-weight:600;color:#4b5563}
.tab.on{background:#c0392b;color:#fff;border-color:#c0392b}
.pane{display:none}.pane.on{display:block}
@media(max-width:640px){table{font-size:12px}td,th{padding:6px 4px}h1{font-size:21px}}
"""


def stock_table(rows, title, show_l3=False):
    sub_col = '<th>申万三级</th>' if show_l3 else ''
    h = [f'<h3>{e(title)}</h3><table><thead><tr><th>#</th><th>名称</th><th>申万二级</th>{sub_col}'
         '<th>涨跌幅</th><th>收盘</th><th>成交额(亿)</th><th>换手率</th><th>自由换手</th>'
         '<th>总市值(亿)</th><th>PE(TTM)</th><th>驱动因素 / 新闻来源</th></tr></thead><tbody>']
    for i, r in enumerate(rows, 1):
        info = N['stocks'].get(r['code'])
        why = (f'<div class="d">{e(info["why"])}</div>{links(info["src"])}'
               if info else '<span class="nosrc">未检索到该股专项新闻，归因见行业级驱动</span>')
        sub3_col = f'<td><span class="tag">{e(r["sub3"])}</span></td>' if show_l3 and r.get('sub3') else ('<td></td>' if show_l3 else '')
        h.append(
            f'<tr><td class="rk">{i}</td>'
            f'<td class="nm">{e(r["name"])}<div class="cd">{e(r["code"])}</div></td>'
            f'<td><span class="tag">{e(r["sub"])}</span></td>{sub3_col}'
            f'<td class="{cls(r["pct"])}">{pct(r["pct"])}</td>'
            f'<td>{num(r["close"])}</td>'
            f'<td>{num((r["amount"] or 0)/1e5)}</td>'
            f'<td>{num(r["turn"])}</td><td>{num(r["freeturn"])}</td>'
            f'<td>{num((r["mv"] or 0)/1e4,1)}</td><td>{num(r["pe"],1)}</td>'
            f'<td style="text-align:left;white-space:normal;min-width:300px;max-width:460px">{why}</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)


def index_table():
    h = ['<table><thead><tr><th>指数</th><th>代码</th><th>涨跌幅</th><th>收盘</th>'
         '<th>成交额(亿)</th><th>5日均量(亿)</th><th>20日均量(亿)</th>'
         '<th>量比(5日)</th><th>量比(20日)</th></tr></thead><tbody>']
    for i in M['indexes']:
        v = i['vr20']
        vc = 'up' if v and v > 1.1 else ('down' if v and v < 0.9 else 'flat')
        h.append(f'<tr><td class="nm">{e(i["name"])}</td><td class="cd">{e(i["code"])}</td>'
                 f'<td class="{cls(i["pct"])}">{pct(i["pct"])}</td><td>{num(i["close"])}</td>'
                 f'<td>{num(i["amt_yi"],1)}</td><td>{num(i["ma5_yi"],1)}</td>'
                 f'<td>{num(i["ma20_yi"],1)}</td><td>{num(i["vr5"])}</td>'
                 f'<td class="{vc}">{num(v)}</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)


def etf_table():
    h = ['<table><thead><tr><th>#</th><th>ETF 名称</th><th>代码</th><th>涨跌幅</th>'
         '<th>收盘</th><th>成交额(亿)</th><th>5日均量(亿)</th><th>20日均量(亿)</th>'
         '<th>量比(20日)</th></tr></thead><tbody>']
    for i, f in enumerate(M['etfs'][:30], 1):
        v = f['vr20']
        vc = 'up' if v and v > 1.1 else ('down' if v and v < 0.9 else 'flat')
        h.append(f'<tr><td class="rk">{i}</td><td class="nm">{e(f["name"])}</td>'
                 f'<td class="cd">{e(f["code"])}</td>'
                 f'<td class="{cls(f["pct"])}">{pct(f["pct"])}</td><td>{num(f["close"],3)}</td>'
                 f'<td>{num(f["amt_yi"])}</td><td>{num(f["ma5_yi"])}</td>'
                 f'<td>{num(f["ma20_yi"])}</td><td class="{vc}">{num(v)}</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)


def crowd_table():
    h = ['<table><thead><tr><th>行业</th><th>今日成交占比</th><th>20日均值</th>'
         '<th>60日分位</th><th>拥挤状态</th><th>换手中位数</th><th>换手均值</th>'
         '<th>加权涨跌幅</th></tr></thead><tbody>']
    for ind, c in M['crowding'].items():
        p = c['share_pctile_60d'] or 0
        st, sc = ('极度拥挤', 'c-hi') if p >= 90 else \
                 (('偏拥挤', 'c-mid') if p >= 70 else
                  (('中性', 'c-mid') if p >= 40 else ('不拥挤', 'c-lo')))
        iv = S['industries'][ind]
        h.append(f'<tr><td class="nm">{e(ind)}</td><td>{num(c["share_now"],2)}%</td>'
                 f'<td>{num(c["share_ma20"],2)}%</td>'
                 f'<td class="crowd {sc}">{num(p,1)}%</td>'
                 f'<td class="crowd {sc}">{st}</td>'
                 f'<td>{num(c["turn_med"])}%</td><td>{num(c["turn_avg"])}%</td>'
                 f'<td class="{cls(iv["pct_w"])}">{pct(iv["pct_w"])}</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)


def leader_crowd():
    """龙头股拥挤度：按成交额取各行业前8"""
    h = ['<table><thead><tr><th>行业</th><th>龙头股</th><th>涨跌幅</th>'
         '<th>成交额(亿)</th><th>换手率</th><th>自由流通换手</th><th>行业成交占比</th>'
         '<th>拥挤信号</th></tr></thead><tbody>']
    for ind, iv in S['industries'].items():
        rows = sorted(iv['all'], key=lambda x: -(x['amount'] or 0))[:8]
        tot = sum(r['amount'] or 0 for r in iv['all']) or 1
        for j, r in enumerate(rows):
            ft = r['freeturn'] or 0
            sig, sc = ('过热', 'c-hi') if ft >= 15 else \
                      (('偏热', 'c-mid') if ft >= 8 else ('正常', 'c-lo'))
            h.append(f'<tr>{"<td class=nm>" + e(ind) + "</td>" if j == 0 else "<td></td>"}'
                     f'<td class="nm">{e(r["name"])}<div class="cd">{e(r["code"])}</div></td>'
                     f'<td class="{cls(r["pct"])}">{pct(r["pct"])}</td>'
                     f'<td>{num((r["amount"] or 0)/1e5,1)}</td>'
                     f'<td>{num(r["turn"])}%</td><td>{num(r["freeturn"])}%</td>'
                     f'<td>{num((r["amount"] or 0)/tot*100)}%</td>'
                     f'<td class="crowd {sc}">{sig}</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)


def sub_table(subs):
    return _sub_table_impl(subs)


def semi_l3_table():
    """半导体申万三级行业排名"""
    sl = S.get('semiconductor_l3', [])
    if not sl: return '<p>暂无半导体三级数据</p>'
    return _sub_table_impl(sl, key='sub3', title='半导体申万三级行业涨跌幅排名（成交额加权）')


def _sub_table_impl(subs, key='sub', title='申万二级行业涨跌幅排名（成交额加权）'):
    mx = max((abs(s['pct']) for s in subs), default=1) or 1
    h = [f'<h3>{title}</h3><table><thead><tr><th>#</th>'
         f'<th>{("申万二级行业" if key=="sub" else "申万三级行业")}</th><th></th><th>加权涨跌幅</th><th>成交额(亿)</th>'
         '<th>成分数</th><th>上涨</th><th>下跌</th></tr></thead><tbody>']
    for i, s in enumerate(subs, 1):
        col = '#c0392b' if s['pct'] > 0 else '#18874a'
        w = abs(s['pct']) / mx * 100
        h.append(f'<tr><td class="rk">{i}</td><td class="nm">{e(s[key])}</td>'
                 f'<td><span class="bar"><i style="width:{w:.0f}%;background:{col}"></i></span></td>'
                 f'<td class="{cls(s["pct"])}">{pct(s["pct"])}</td>'
                 f'<td>{num(s["amt_yi"])}</td><td>{s["n"]}</td>'
                 f'<td class="up">{s["up"]}</td><td class="down">{s["down"]}</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)


def build():
    p = []
    p.append(f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>TMT 四行业收盘复盘 · 2026-12-22（数据日 12/21）</title><style>{CSS}</style></head><body>
<header><div class="wrap"><h1>TMT 四行业收盘复盘 · 2026-12-22（数据日 12/21 收盘）</h1>
<div class="sub">电子 / 通信 / 计算机 / 传媒（申万一级） · 行情数据日 2026-12-21（Wind 最新 EOD） · 收盘复盘含 12/22 全天动态（沪指-0.58%报3603.06险守3600、创业板-3.40%、科创50-3.73%、超4400股飘绿，TMT全线重挫：通信-6.35%领跌两市/半导体-4.25%/电子-4.22%/计算机-2.07%/传媒-1.31%最抗跌；AI硬件链崩塌·新易盛跌超10%/源杰/电科芯片/深南电路跌停、网安量子退潮·东信和平/汇源通信/二六三/格尔软件跌停；稀土/白酒/银行/海南自贸/机器人逆势；驱动=美国《出口管制现代化法案》两院331票通过交特朗普签署+10Y美债重返5.02%+网安获利了结PQC证伪） ·
数据源 Wind 金融数据库 + Alpha派投研 + Web Search · 生成时间 {e(S["generated_at"][:19])}</div></div></header><div class="wrap">''')

    # KPI
    p.append('<div class="grid">')
    for ind, iv in S['industries'].items():
        c = M['crowding'][ind]
        p.append(f'''<div class="kpi"><div class="lb">{e(ind)}（申万）成交额加权涨跌幅</div>
<div class="vl {cls(iv["pct_w"])}">{pct(iv["pct_w"])}</div>
<div class="ex">{iv["count"]} 只成分 · <span class="up">{iv["up"]}涨</span> /
<span class="down">{iv["down"]}跌</span> · 成交 {num(iv["amt_yi"],0)} 亿 ·
占全市场 {num(c["share_now"],2)}%（60日 {num(c["share_pctile_60d"],1)} 分位）</div></div>''')
    p.append('</div>')

    # 全景解读
    p.append('<h2>一、当日市场全景与驱动</h2>')
    elec = S["industries"]["电子"]
    comm = S["industries"]["通信"]
    comp = S["industries"]["计算机"]
    media = S["industries"]["传媒"]
    top_g = max(elec["gainers"][:3], key=lambda x: x["pct"])
    top_l = max(elec["losers"][:3] + comm["losers"][:3], key=lambda x: abs(x["pct"]))
    total_amt = sum(S["industries"][ind]["amt_yi"] for ind in ["电子","通信","计算机","传媒"])
    p.append(f'<div class="note"><b>一句话概括：</b>'
             f'数据日12/21（周一，Wind最新EOD）TMT四行业成交额加权<b>全线大涨</b>：计算机 <b>{pct(comp["pct_w"])}</b>（358只348涨10跌、成交1499.06亿，软件开发+7.89%领涨、高伟达/亚信集团20cm涨停，<b>四行业领涨</b>）> 传媒 <b>{pct(media["pct_w"])}</b>（130只123涨7跌、成交461.93亿，广告营销+6.44%/影视院线+5.55%，ST华谊/华智数媒/元隆雅图涨停）> 通信 <b>{pct(comm["pct_w"])}</b>（128只115涨13跌、成交858.57亿，通信服务+4.60%领涨、南凌科技20cm/国盾量子+11.05%）> 电子 <b>{pct(elec["pct_w"])}</b>（521只414涨101跌、成交2906.62亿<b>四行业最大</b>，消费电子+4.08%领涨、安路科技+11.56%/蓝思科技+11.37%）。半导体申万三级7细分「3涨4跌、设计领涨/制造领跌」：模拟+1.174%/数字设计+1.172%/材料+1.034%/设备-1.005%/分立-1.179%/封测-1.202%/<b>制造-2.673%领跌</b>。'
             f'12/21（数据日）是12/18「四行业全线下跌」后的<b>强势反弹日</b>：网络安全/量子科技/AI安全爆发（安恒/亚信/三未信安/三六零近40股涨停、海能达/太极股份3连板）+AI应用/数据要素（国家数据集团成立+中国软件/税友股份涨停），计算机主力净流入105.56亿居两市第一、软件开发51.60亿、传媒43.43亿；两市成交1.36万亿、超4700股飘红。'
             f'今日12/22（周二）收盘「TMT全线重挫、通信领跌两市、AI硬件链崩塌」：<b>沪指-0.58%报3603.06险守3600/深成-1.95%报10621.37/创业板-3.40%报2284.84/科创50-3.73%/北证50-3.01%，成交14340亿放量741亿、36涨停28跌停</b>；<b>申万TMT：通信-6.35%（领跌两市）> 半导体-4.25% > 电子-4.22% > 计算机-2.07% > 传媒-1.31%（最抗跌）</b>。通信设备板块-7.54%（86只仅1只涨）、元件-7.06%（61只仅1只涨）。<b>AI硬件算力链崩塌</b>：中际旭创/新易盛/天孚通信/源杰科技/电科芯片/深南电路/沪电股份/致尚科技集体大跌（新易盛跌超10%）；<b>网络安全/量子科技集体退潮</b>（东信和平/汇源通信/二六三/格尔软件/神州信息跌停）；逆势=稀土/房地产服务/白酒+2.01%/国有大行+1.51%/食品/海南自贸/减速器机器人。'
             f'核心催化：①<b>美国《2026年出口管制现代化法案》两院通过（331票全票、含MATCH法案、交特朗普签署）</b>→商务部答问「若一意孤行必反制」，国产替代中长期强化、短期利好兑现，半导体设备/光通信/算力链承压；②<b>10年美债重返5.02%+海外AI融资/交付约束</b>→高估值成长估值压缩、硬件贝塔敞口最大；③<b>网安/量子「事件驱动转兑现/证伪」</b>（多家公司披露PQC敞口有限）+计算机98.3极度拥挤兑现；④<b>OpenAI GPT-Ada+英伟达SuperSONIC+九部门人形机器人标准指南</b>→减速器/机器人少数逆势主线。'
             f'判断：12/22收盘 TMT=「外部监管+利率双击下的AI硬件链崩溃、事件驱动型回撤」——通信(光模块出口敞口)领跌、计算机/传媒因拥挤度兑现但基本面有支撑而相对抗跌。关键抓手=拥挤度分位：<b>计算机98.3极度拥挤（最高、已退潮释放）</b>、传媒50.0中性、通信11.7不拥挤（但监管直接冲击反而领跌，拥挤度非唯一变量）、<b>电子3.3不拥挤（深出清）</b>。后续盯三点：①芯片法案签署与实施细则、商务部「远程算力」规制框架、盟友设备维保边界（直接决定光通信/设备链修复节奏）；②国内网安需求「订单化」进展（监管行动+金融IT安全预算）能否对冲主题回撤；③人形机器人政策催化能否从「逆势主线」扩散为趋势主线。'
             f'数据源：Wind金融数据库 + Alpha派投研 + Web Search。</div>')
    p.append('<div class="card">')
    for m in N['macro']:
        p.append(f'<div class="dyn"><div class="t">{e(m["t"])}</div>'
                 f'<div class="d">{e(m["d"])}</div>{links(m["src"])}</div>')
    p.append('</div>')

    # 分行业
    p.append('<h2>二、分行业涨跌幅榜与归因</h2>')
    p.append('<div class="tabs">')
    for i, ind in enumerate(S['industries']):
        p.append(f'<div class="tab{" on" if i == 0 else ""}" data-t="{i}">{e(ind)}</div>')
    p.append('</div>')
    for i, (ind, iv) in enumerate(S['industries'].items()):
        p.append(f'<div class="pane{" on" if i == 0 else ""}" id="p{i}"><div class="card">')
        p.append(f'<h3>{e(ind)}（申万一级）行业解读</h3>'
                 f'<div class="dyn"><div class="d">{e(N["industry_view"][ind])}</div></div>')
        p.append(sub_table(iv['subs']))
        p.append('</div><div class="card">')
        p.append(stock_table(iv['gainers'], f'{ind} · 涨幅前 {iv["topn"]}'))
        p.append('</div><div class="card">')
        p.append(stock_table(iv['losers'], f'{ind} · 跌幅前 {iv["topn"]}'))
        p.append('</div></div>')

    # 半导体三级行业明细
    p.append('<h2>三、半导体细分赛道全景</h2>')
    p.append('<div class="card">')
    sl3 = S.get("semiconductor_l3", [])
    top_l3 = sl3[0] if sl3 else {}
    bot_l3 = sl3[-1] if sl3 else {}
    p.append(f'<div class="dyn"><div class="d">半导体板块12/21「3涨4跌、设计领涨/制造领跌」（申万电子半导体二级口径、三级7个细分「高低切换」），较12/18「制造领涨」切换到「设计/材料领涨、制造/设备/分立回调」，由「芯片法案落地后的国产制造链高位兑现+端侧AI/硅片景气」驱动——三级行业结构（成交额加权，按涨幅降序）：'
             f'模拟芯片设计+1.174%（成交131.36亿，36只29涨7跌——<b>领涨</b>）；'
             f'数字芯片设计+1.172%（成交704.78亿、成交额三级第一，57只47涨10跌）；'
             f'半导体材料+1.034%（成交184.54亿，30只21涨6跌——中晶科技/立昂微）；'
             f'半导体设备-1.005%（成交293.29亿，27只12涨15跌）；'
             f'分立器件-1.179%（成交104.89亿，18只12涨5跌）；'
             f'集成电路封测-1.202%（成交101.72亿，14只10涨4跌）；'
             f'集成电路制造-2.673%（成交110.91亿，7只4涨3跌——<b>领跌</b>，中芯/华虹高位兑现）。'
             f'结构含义：12/21半导体呈「设计/材料强、制造/设备弱」——数字设计/模拟/材料（+1.172%/+1.174%/+1.034%）受「端侧AI/消费电子增量+环球晶圆产能售罄硅片景气」驱动走强，前期领涨的制造链（-2.673%、12/18曾+2.721%）与设备（-1.005%）回落，是国产替代主线从「制造端」向「设计端/材料端」的再切换。'
             f'核心催化（12/22收盘）：①<b>美国《2026年出口管制现代化法案》两院通过（331票全票、含MATCH法案，浸没式DUV光刻机+先进设备维保纳入限制、交特朗普签署）</b>→国产替代中长期强化、短期利好兑现，12/22收盘半导体-4.25%（183只仅11涨）、元件-7.06%、电子化学品大跌，制造/设备/材料齐跌；②<b>硅片景气是少数亮点</b>：环球晶圆2027年12/8/6英寸产能全部售罄、报价全线上调1/1生效、部分客户预付半年货款、美光认购可转债锁定供应→国内12英寸扩产商订单覆盖率提升；③<b>设备/材料订单</b>：精测电子签1.58亿量检测订单（膜厚/OCD/电子束14nm以下小批量交付）、天承科技实控人增持1-2亿；④<b>光芯片/光模块</b>：源杰科技跌停、以太网光模块26年销售+117%但2027/2028增速下修至47%/20%、供需或转过剩。中长期「国产替代+芯片法案倒逼+AI算力增量」主逻辑不变，半导体材料（硅片）+设备国产替代（精测/至纯）+数字设计（端侧AI）是中线右侧，短期规避高估值硬件链（CPO/PCB/高频元件）与监管冲击下光通信算力链，电子拥挤度3.3分位深出清但外部监管冲击下贝塔敞口大、待法案细节落地。'
             f'数据源：Wind金融数据库 + Alpha派投研。</div></div>')
    p.append(semi_l3_table())
    p.append('</div>')

    # 半导体整体涨幅前20 / 跌幅前20
    semi_rows = [r for r in S['industries']['电子']['all'] if r.get('sub3')]
    semi_by_pct_asc = sorted(semi_rows, key=lambda x: x['pct'])
    semi_by_pct_desc = sorted(semi_rows, key=lambda x: -x['pct'])
    p.append('<div class="card">')
    p.append(stock_table(semi_by_pct_desc[:20], '半导体 · 涨幅前 20', show_l3=True))
    p.append('</div><div class="card">')
    p.append(stock_table(semi_by_pct_asc[:20], '半导体 · 跌幅前 20', show_l3=True))
    p.append('</div>')

    # 各三级细分行业涨跌幅前五
    p.append('<div class="card"><h3>半导体三级细分行业涨跌幅前五</h3>')
    sub3_list = ['分立器件','半导体材料','数字芯片设计','模拟芯片设计','集成电路制造','集成电路封测','半导体设备']
    p.append('<div class="tabs">')
    for i, s3 in enumerate(sub3_list):
        p.append(f'<div class="tab{" on" if i == 0 else ""}" data-st="{i}">{e(s3)}</div>')
    p.append('</div>')
    for i, s3 in enumerate(sub3_list):
        ss = [r for r in semi_rows if r['sub3'] == s3]
        ss_d = sorted(ss, key=lambda x: -x['pct'])
        ss_a = sorted(ss, key=lambda x: x['pct'])
        p.append(f'<div class="pane{" on" if i == 0 else ""}" id="s{i}">')
        p.append(f'<div style="margin-bottom:16px">{stock_table(ss_d[:5], f"{s3} · 涨幅前五", show_l3=False)}</div>')
        p.append(stock_table(ss_a[:5], f"{s3} · 跌幅前五", show_l3=False))
        p.append('</div>')
    p.append('</div>')

    p.append('<h2>四、相关指数与 ETF 成交量</h2>')
    p.append('<div class="card"><h3>主要指数（按 20 日量比降序）</h3>'
             '<div class="d" style="color:#6b7280;font-size:12.5px;margin-bottom:10px">'
             '量比 = 当日成交额 / N 日均成交额。&gt;1.1 视为放量（红），&lt;0.9 视为缩量（绿）。</div>'
             + index_table() + '</div>')
    p.append('<div class="card"><h3>相关主题 ETF（按当日成交额降序 Top30）</h3>'
             + etf_table() + '</div>')

    # 拥挤度
    p.append('<h2>五、交易拥挤度</h2>')
    p.append('''<div class="note"><b>口径说明：</b>行业拥挤度以「该行业成交额占全市场成交额比重」
为核心指标，并给出该比重在最近 60 个交易日中的分位数。分位 ≥90% 记为极度拥挤，70%-90% 偏拥挤，
40%-70% 中性，&lt;40% 不拥挤。个股层面用自由流通换手率：≥15% 过热，8%-15% 偏热。</div>''')
    p.append('<div class="card"><h3>行业层面拥挤度</h3>' + crowd_table() + '''
<div class="dyn" style="margin-top:14px"><div class="d">
<b>解读：</b>12/21数据日拥挤度呈「计算机极度拥挤、传媒中性、通信电子不拥挤/深出清」的分化——<b>计算机10.954%分位98.3</b>（<b>极度拥挤、四行业最高</b>，网安/量子+国产算力+AI应用抱团，12/21领涨后12/22退潮验证「极度拥挤兑现」，但因有国产算力/数据要素基本面支撑，收盘-2.07%相对抗跌）；传媒3.376%分位50.0（中性，12/21+3.73%反弹后快速修复，收盘-1.31%四行业最抗跌）；通信6.274%分位11.7（不拥挤，但12/22因美国芯片出口管制直接冲击光模块出口敞口反而领跌-6.35%，说明拥挤度非唯一变量——外部监管冲击可碾压低拥挤）；<b>电子21.240%分位3.3</b>（<b>不拥挤、四行业最低、深出清</b>，但12/22仍-4.22%，贝塔敞口最大）。结构含义：①本次回撤由「外部监管+利率」触发，叠加主题脉冲后的获利了结与证伪，<b>硬件（半导体/光通信）贝塔敞口最大</b>；②拥挤度解释了相对强弱——计算机（-2.07%）/传媒（-1.31%）因拥挤兑现+低拥挤而相对抗跌，通信/电子虽低拥挤但受监管直接冲击领跌；③通信11.7不拥挤对应光模块「易中天」深蹲后的中长期修复机会（订单+1.6T升级）。后续盯三点：①芯片法案签署细则、商务部「远程算力」规制框架、盟友设备维保边界；②国内网安「订单化」进展对冲主题回撤；③人形机器人政策催化能否从「逆势主线」扩散为趋势主线。短期策略「规避监管直接冲击的光通信/算力硬件链，聚焦深出清的半导体材料（硅片）+数字设计（端侧AI）+果链，计算机拥挤兑现后低吸网安龙头」。</div></div></div>''')
    p.append('<div class="card"><h3>行业龙头股拥挤度（各行业成交额前 8）</h3>'
             + leader_crowd() + '</div>')

    # 来源
    p.append('<h2>六、新闻来源汇总</h2><div class="card">')
    for s in N['sources']:
        p.append(f'<div class="dyn"><div class="t"><a class="src" href="{e(s["url"])}" '
                 f'target="_blank" rel="noopener">{e(s["media"])}↗</a> {e(s["title"])}</div>'
                 f'<div class="cd">{e(s["url"])}</div></div>')
    p.append('</div>')

    p.append('''<footer>数据来源：Wind 金融数据库（行情/申万分类/指数/ETF）与公开财经媒体报道。
本页面为量化复盘工具输出，所有内容仅供研究参考，不构成任何投资建议。</footer></div>
<script>
(function(){
function tabs(sel,prefix){
 document.querySelectorAll(sel).forEach(function(t){
  t.addEventListener('click',function(){
   document.querySelectorAll(sel).forEach(function(x){x.classList.remove('on')});
   t.classList.add('on');
   var id=prefix+(t.dataset.t||t.dataset.st);
   document.querySelectorAll('[id^="'+prefix+'"]').forEach(function(x){x.classList.remove('on')});
   document.getElementById(id).classList.add('on');
  });
 });
}
tabs('[data-t]','p');
tabs('[data-st]','s');
})();
</script></body></html>''')

    f = os.path.join(SITE, 'index.html')
    open(f, 'w').write(''.join(p))
    print('generated', f, os.path.getsize(f), 'bytes')


if __name__ == '__main__':
    build()
