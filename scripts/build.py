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
<title>TMT 四行业收盘复盘 · 2026-12-18（数据日 12/17）</title><style>{CSS}</style></head><body>
<header><div class="wrap"><h1>TMT 四行业收盘复盘 · 2026-12-18（数据日 12/17 收盘）</h1>
<div class="sub">电子 / 通信 / 计算机 / 传媒（申万一级） · 行情数据日 2026-12-17（Wind 最新 EOD） · 收盘复盘含 12/18 全天动态（沪指+0.10%报3619.74险守3600/深成-0.84%/创业板-1.19%报2338.39，成交1.36万亿缩量40亿、1584涨3423跌57涨停；隔夜纳指+4.14%/英伟达+11.75%情绪外溢致高开，但元件-2.34%/CPO-2.21%/半导体-0.09%冲高回落、通信设备主力净流出53.03亿，海南自贸/旅游酒店逆势爆发分流科技资金，网络安全二六三8天6板分化） ·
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
             f'数据日12/17（Wind最新EOD）TMT四行业成交额加权「三涨一跌、通信领涨/传媒领跌」：通信 <b>{pct(comm["pct_w"])}</b>（128只93涨33跌、成交1152.19亿、<b>四行业领涨</b>，广和通+19.99%/线上线下+12.16%/二六三+10.04%，光模组+网安双主线）> 电子 <b>{pct(elec["pct_w"])}</b>（521只316涨195跌、成交3458.64亿<b>四行业最大</b>，慧为智能+30%/统联精密+15.54%/天键股份+10.92%，消费电子/元件领涨）> 计算机 <b>{pct(comp["pct_w"])}</b>（358只247涨104跌、成交1214.41亿，思特奇20CM/盛邦安全+16.03%/绿盟科技+12.04%网安爆发，但浙大网新/荣联科技/常山北明跌停、IT服务分化）> 传媒 <b>{pct(media["pct_w"])}</b>（130只34涨88跌、成交295.27亿、<b>四行业唯一下跌</b>，上海电影-6.61%/ST华扬-6.54%/文投控股-3.68%）。半导体申万三级7细分「3涨4跌、数字设计领涨/设备领跌」：数字芯片设计+1.78%/模拟+1.378%/分立+0.358%/制造-0.611%/封测-0.988%/材料-1.077%/设备-2.282%。'
             f'12/17（数据日）呈「通信/光通信领涨、半导体高低再切换、计算机网安强IT服务弱」：光通信「订单锚」延续、数字/模拟芯片设计领涨半导体三级，前期领涨的半导体设备/制造/封测全面回调。'
             f'今日12/18（周五）收盘「高开低走、海南自贸/旅游逆势爆发、光通信/元件/CPO高位兑现」：沪指+0.10%报3619.74险守3600/深成-0.84%/<b>创业板-1.19%报2338.39</b>、成交1.36万亿缩量40亿、1584涨3423跌57涨停。盘面「<b>隔夜美股AI芯片满血复活（纳指+4.14%/费半两日+8.65%/英伟达+11.75%）</b>致TMT早盘高开（超4600只飘红、通信设备/元件/半导体/消费电子领涨），但随即高开低走——<b>元件-2.34%/CPO-2.21%/半导体-0.09%全面翻绿、通信设备主力净流出53.03亿居首（新易盛-12.01亿/东山精密-9.72亿/中际旭创-6.25亿）</b>；午后<b>海南自贸港/旅游酒店/免税/白酒逆势爆发（国家移民管理局12/17新增20国免签、政策适用国增至81个）</b>分流科技资金。少数强势：端侧AI<b>国光电器9天5板</b>、光纤<b>汇源通信3连板</b>、芯片链诚邦股份9天5板/电子城7天4板、存储<b>长鑫科技净流入9.09亿居首</b>。'
             f'核心催化：①<b>隔夜美股AI芯片满血复活——纳指+4.14%/费半两日+8.65%/英伟达+11.75%</b>+中美元首会晤芯片合作表述→A股TMT高开，但被高开低走兑现、资金由拥挤的元件/CPO向存储与设备材料腾挪；②<b>光通信「订单锚」延续（源杰17.8亿大单+中际旭创订单覆盖2027全年+微软空芯光纤扩十倍+摩根大通上调2030光模块市场至880亿美元）</b>但12/18 CPO-2.21%/净流出超110亿剧烈兑现；③网络安全/量子科技爆发（工信部AI反诈+抗量子密码迁移+谷歌Gemini Titanium）但二六三冲高回落净流出5.62亿；④端侧AI/消费电子（OpenAI上海子公司+首款硬件2027Q2量产600-700万台）。'
             f'判断：12/18收盘 TMT=「海外情绪外溢的硬件端高开、但光通信/元件/CPO高位兑现与资金高低切并存」的结构性行情（Alpha派 PaiPai Think，34引用+财信证券晨会纪要），主线「订单锚+海外映射」不变，但存量资金在科技成长内部二次腾挪、量能1.36万亿持续偏低。关键抓手=拥挤度分位：<b>通信91.7分位极度拥挤（最高、光模组高位补跌已兑现）</b>、计算机85.0偏拥挤（网安量子抱团+国产算力老龙失血）、电子58.3中性、<b>传媒11.7不拥挤（最低、再度深出清为AI内容留修复空间）</b>。后续盯三点：①光通信「易中天」高位兑现与订单交付节奏；②中美芯片共识细则落地与国产算力链修复持续性；③海南自贸/大消费对科技资金的持续分流，与端侧AI量产时间表。'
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
    p.append(f'<div class="dyn"><div class="d">半导体板块12/17「3涨4跌、数字设计领涨/设备领跌」（申万电子半导体二级口径、三级7个细分「高低再切换」），较12/16「分立领涨」再切换到「数字/模拟设计领涨、制造/封测/设备全面回调」，消费电子/端侧AI驱动的设计端走强——三级行业结构（成交额加权，按涨幅降序）：'
             f'数字芯片设计+1.78%（成交763.87亿、成交额居三级第一，57只43涨14跌——<b>领涨</b>，电科芯片+10.04%/瑞芯微/摩尔线程）；'
             f'模拟芯片设计+1.378%（成交151.8亿，36只32涨4跌——电科芯片/纳芯微）；'
             f'分立器件+0.358%（成交146.82亿，18只9涨9跌——光芯片/功率）；'
             f'集成电路制造-0.611%（成交116.85亿，7只3涨4跌——中芯/华虹回调）；'
             f'集成电路封测-0.988%（成交109.26亿，14只4涨10跌）；'
             f'半导体材料-1.077%（成交187.49亿，30只7涨21跌）；'
             f'半导体设备-2.282%（成交331.13亿，27只3涨24跌——<b>领跌、拓荆科技-5.80%</b>）。'
             f'结构含义：12/17半导体呈「高低持续轮动、设备制造调整」——数字/模拟设计（+1.78%/+1.378%）领涨，前期领涨半导体的设备（-2.282%）、材料（-1.077%）、封测（-0.988%）、制造（-0.611%）全面回调，是消费电子/端侧AI驱动的设计端接力、设备拥挤后调整。'
             f'核心催化（12/18收盘）：①<b>隔夜纳指+4.14%/费半两日+8.65%/英伟达+11.75%</b>+中美元首芯片合作表述→半导体早盘高开（诚邦股份/至纯科技/康强电子涨停），但收盘半导体板块指数<b>-0.09%翻绿（主力净流出6.77亿）</b>，仅存储与设备封测材料维持结构性强势；②<b>存储链「费半给想象、美光盘后给冷水」</b>（美光与苹果85亿本土存储协议2028年才投产+周四盘后财报待验证，长鑫科技+2.12%逆势净流入9.09亿居首）；③<b>端侧AI/消费电子（OpenAI上海子公司+首款硬件2027Q2量产600-700万台）</b>→数字设计（瑞芯微/电科芯片）核心驱动但12/18均净流出；④半导体设备/材料景气（MFC缺货蔓延、先进逻辑2027扩产上修、12英寸硅片企稳——蓝宝书heat6-8）结构性支撑。中长期「国产替代+涨价+AI算力增量」主逻辑不变，但半导体设备已入调整、存储/被动件仍有基本面约束，电子链「存储（长鑫/DRAM涨价）+设备封测材料（诚邦/至纯/康强）>设计（端侧AI增量）>元件/CPO（拥挤兑现）」。电子拥挤度58.3分位中性，聚焦「存储（长鑫科技）+半导体设备封测材料（诚邦股份/至纯科技/康强电子）右侧」，规避元件与设备高位（东山精密-9.72亿净流出/拓荆科技）——须警惕海外芯片反弹的情绪透支与美光财报指引。'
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
<b>解读：</b>12/17数据日拥挤度呈「通信极度拥挤、计算机偏拥挤、电子中性、传媒再度深出清」的分化——<b>通信8.469%分位91.7</b>（<b>极度拥挤、四行业最高</b>，光通信/网安多头连续加仓后筹码升至高位，对应12/18光通信高开低走、CPO主力净流出超110亿/通信设备53.03亿的剧烈兑现）；<b>计算机8.927%分位85.0</b>（偏拥挤，网安/量子抱团+国产算力老龙失血并存）；电子25.423%分位58.3（<b>中性</b>，半导体/消费电子右侧资金回流但强弱分化，元件设备高开低走）；<b>传媒2.17%分位11.7</b>（<b>不拥挤、四行业最低、再度深出清</b>，为后续AI内容/新品周期留出修复空间）。结构含义：①通信91.7极度拥挤在12/18兑现为光模块/元件高位补跌（CPO-2.21%/元件-2.34%）；②计算机85.0偏拥挤对应网安/量子抱团与IT服务/国产算力老龙的持续失血，二六三冲高回落净流出5.62亿即分化信号；③传媒11.7深出清对应「低估值+AI内容供给侧」，等待国产大模型ARR放量（阿里破300亿/字节超500亿）与AI中长剧/世界模型新品周期兑现；④资金12/18由拥挤的科技题材向海南自贸/旅游（国家移民管理局20国免签）与存储/设备材料腾挪，是中「高低切」。后续盯三点：①通信高度拥挤能否消化，否则光模块（易中天）补跌；②国产算力链与海外算力链在「中美芯片共识」下的再平衡；③传媒11.7深出清+大模型商业化（MaaS ARR）能否触发右侧修复。短期策略「聚焦光通信订单主线/半导体存储与设备材料右侧、规避光模块/元件/半导体设计等偏拥挤高位题材」。</div></div></div>''')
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
