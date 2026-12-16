import argparse
import json
import os
import re
import smtplib
import ssl
import sys
import webbrowser
from source import OUT, fetch
from skills import PRIVATE, extract
from analysis_model import load_profile, analyze
from report import render
from pathlib import Path

def log(*args):
    print(*args,flush=True)

def deliver(msg):
    address = os.getenv('QQ_EMAIL')
    password = os.getenv('QQ_SMTP_CODE')
    if not address and os.name=='nt':
        from vault import protect
        address = (PRIVATE/'mail.txt').read_text().strip()
        password = protect((PRIVATE/'qq.dpapi').read_bytes(),True).decode()
    if not address or not password or not re.fullmatch(r'[\w.-]+@qq\.com',address):
        raise RuntimeError('未配置 QQ 邮箱或 SMTP 授权码')
    msg['From'] = address
    msg['To'] = address
    smtp = smtplib.SMTP_SSL('smtp.qq.com',465,timeout=30,context=ssl.create_default_context())
    try:
        smtp.login(address,password)
        errors = smtp.send_message(msg)
        if errors:
            raise RuntimeError('邮件遭拒收')
    finally:
        smtp.close()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--send',action='store_true')
    parser.add_argument('--open',action='store_true')
    parser.add_argument('--prepared',action='store_true')
    args = parser.parse_args()
    send = args.send or os.getenv('DELIVER')=='true'
    log('\n  AI 求职情报 Agent    |    上海 · 实习    |    '+('正式发送' if send else '预览模式')+'\n')
    if args.prepared:
        data=json.loads((OUT/'analysis.json').read_text(encoding='utf8'))
        log(data['status'])
    else:
        log('[1/5] 读取 BOSS 直聘上海站')
        data=fetch()
        log('[2/5] 读取个人技能地图')
        doc = Path.home()/'Desktop/RESUME/简历 第四版.docx'
        if doc.exists() and not os.getenv('PROFILE_JSON'):
            PRIVATE.mkdir(exist_ok=True)
            (PRIVATE/'skills.json').write_text(json.dumps(extract(doc),ensure_ascii=False,indent=2),encoding='utf8')
        profile = load_profile()
        log('  提取到',len(profile['evidence']),'项背景和技能证据')
        log('[3/5] 正在调用大模型，逐项评估匹配度')
        data=analyze(data,profile)
    log('[4/5] 生成 HTML 日报和邮件')
    seen_path = OUT/'seen.json'
    seen = set(json.loads(seen_path.read_text())) if seen_path.exists() else set()
    msg,fresh=render(data,seen)
    (OUT/'daily.eml').write_bytes(msg.as_bytes())
    if not os.getenv('GITHUB_ACTIONS'):
        for j in sorted(data['jobs'],key=lambda j:-j['score']):
            log(f"  {j['score']:>3} 分  {j['公司']} · {j['岗位']}  [{j['来源']}]")
    if send:
        log('[5/5] 通过 QQ SMTP 加密发送')
        deliver(msg)
        log('  已收到 QQ SMTP 服务器接受回执')
        seen_path.write_text(json.dumps(sorted(seen|fresh)))
    else:
        log('[5/5] 仅预览，未发送邮件')
    log('  日报已保存至 reports/daily.html\n')
    if args.open:
        webbrowser.open((OUT/'daily.html').as_uri())

if __name__=='__main__':
    try:
        main()
    except Exception as error:
        print('运行中止',type(error).__name__,str(error) if type(error)==RuntimeError else '请检查网络、模型登录或邮件配置。',flush=True)
        sys.exit(1)
