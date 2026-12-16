from html import escape as e
from source import BASE, HOME, DEEP, OUT
from email.message import EmailMessage
from email.utils import formatdate,make_msgid
from email.policy import SMTP

def render(data,seen):
    jobs = sorted(data['jobs'],key=lambda j:(j['来源']=='本次读取',j['score']),reverse=True)
    live = [j for j in jobs if j['来源']=='本次读取']
    fresh = {j['id'] for j in live} - seen
    high = sum(j['score']>=80 for j in live)
    title = 'AI 求职情报日报'
    metrics = ''.join(f'<td width="33%" align="center" style="padding:14px 0;background:#e8f6f3;color:#28615b;font-size:13px"><strong style="font-size:28px;color:#075e56">{v}</strong><br>{k}</td>'
                      for k,v in [('实时入选',len(live)),('首次收录',len(fresh)),('优先了解',high)])
    rows = ''
    plain = [title+'   '+data['time'],data['status'],f'实时入选 {len(live)}，首次收录 {len(fresh)}，优先了解 {high}']
    for j in jobs:
        url = BASE+j['id']+'.html'
        label = '首次收录' if j['id'] in fresh else j['来源']
        plain += ['',f"{j['岗位']} | {j['公司']} | {j['score']} 分 · {label}",j['要求'],j['why'],j['next'],url]
        rows += f"""<tr><td style="border-bottom:1px solid #dae5e6;padding:22px 0">
        <table width="100%" role="presentation"><tr><td style="font-size:14px;color:#526475">{e(j['公司'])} · {label}</td>
        <td align="right" width="86" style="color:#08786c;font-size:20px"><b>{j['score']} 分</b></td></tr></table>
        <a style="font-size:19px;color:#102f49;font-weight:bold;text-decoration:none" href="{url}">{e(j['岗位'])} ↗</a>
        <div style="color:#627589;font-size:14px;margin:5px 0 12px">{e(j['要求'])}</div>
        <div style="font-size:15px"><b>匹配依据　</b>{e(j['why'])}<br><b>下一步　　</b>{e(j['next'])}</div></td></tr>"""
    note = '' if len(live)==len(jobs) else '含历史快照，仅供练习，请先确认是否在招。'
    plain += ['',note,'今日练习',data['advice'],data['model']]
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title></head>
    <body style="margin:0;background:#edf2f5;color:#21394b;font:16px/1.75 'Microsoft YaHei',sans-serif">
    <table role="presentation" width="100%" style="max-width:700px;margin:18px auto;background:white;border-collapse:collapse">
    <tr><td style="padding:26px 5%;background:#102e48;color:white">
    <div style="color:#87dfcc;font-size:13px;letter-spacing:1px">上海　/　实习观察　　 {data['time']} 北京时间</div>
    <h1 style="font-size:28px;margin:5px 0">{title}</h1>
    <div style="font-size:13px;color:#d6e4ef">BOSS 直聘 · {e(data['status'])}</div></td></tr>
    <tr><td style="padding:20px 5%"><table role="presentation" width="100%"><tr>{metrics}</tr></table>
    <div style="font-size:13px;color:#976222">{note}</div>
    <table role="presentation" width="100%">{rows}</table>
    <div style="background:#f0f6fc;padding:16px 20px;margin:22px 0"><b>今日练习</b><br>{e(data['advice'])}</div>
    <div style="font-size:12px;color:#5c7184">{e(data['model'])} · 80 分以上优先了解。分数不代表录取概率。<br>
    首次收录按当前运行环境的发送历史去重，快照不计入统计。<br>
    <a href="{HOME}">上海首页</a>　<a href="{DEEP}">深度学习实习专题</a>　岗位状态及薪酬以原页为准。</div>
    </td></tr></table></body></html>"""
    (OUT/'daily.html').write_text(page,encoding='utf8')
    msg = EmailMessage(policy=SMTP)
    msg['Subject'] = title+' | '+data['time'][:10]+f' | 上海 · {len(live)} 个实时匹配'+('（含快照）' if note else '')
    msg['Date'] = formatdate(localtime=True)
    msg['Message-ID'] = make_msgid(domain='qq.com')
    msg.set_content('\n'.join(plain))
    msg.add_alternative(page,subtype='html')
    return msg,fresh
