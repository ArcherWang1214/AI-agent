"""BOSS Shanghai public listings. Only use unauthenticated pages."""
import html
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'reports'
ZONE = timezone(timedelta(hours=8))
HOME = 'https://www.zhipin.com/shanghai/?seoRefer=index'
DEEP = 'https://www.zhipin.com/zhaopin/e622345daa639a791HV429W9FA~~/'
BASE = 'https://www.zhipin.com/job_detail/'
BACKUP = [
    ('6638bab7349300ec0nBy2ty-GVJV','大模型算法实习生','动念涌现','上海静安区西藏北路 · 本科 · 1000–1500元/天 · 微调与对齐'),
    ('7b0a884a858b05390nJ_2ty1ElBV','机器学习实习生','上海玄信','上海浦东新区陆家嘴 · 本科 · 750–1500元/天 · 量化研究'),
    ('3a9f8b301036cae81HBz3tq-EFRZ','CV算法实习生','蜜度','上海浦东新区张江 · 硕士 · 300–350元/天 · 计算机视觉')
]
def clean(s):
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', s)).split())

def find(pattern,s):
    m = re.search(pattern,s,re.S)
    return clean(m.group(1)) if m else ''

def parse(page):
    company = ''
    cards = {}
    for a in re.finditer(r'<a\b([^>]*)>(.*?)</a>',page,re.S|re.I):
        attrs, body = a.groups()
        if 'company-info-top' in attrs:
            company = find(r'<h3[^>]*>(.*?)</h3>',body)
        m = re.search(r'/job_detail/([A-Za-z0-9_~-]+)\.html', attrs)
        if not m:
            continue
        name = find(r'<p class="name"[^>]*>(.*?)</p>',body)
        info = find(r'<p class="job-text"[^>]*>(.*?)</p>',body)
        if name:
            firm = company if 'company_job_' in attrs else find(
                r'class="user-info".*?<span class="name">(.*?)</span>',page[a.end():a.end()+1500])
            salary = find(r'class="salary"[^>]*>(.*?)</p>',body)
            info = ' · '.join(x for x in (info,salary) if x)
        else:
            name = find(r'<(?:h3|span)[^>]*>(.*?)</(?:h3|span)>',body) or clean(body)[:70]
            tail = page[a.end():a.end()+1800].split('/job_detail/')[0]
            info = clean(tail)[:145]
            firm = find(r'href="/gongsi/[^"]+"[^>]*>(.*?)</a>',tail)
        if name and '上海' in info:
            cards[m[1]] = [name[:85],firm[:40] or '企业名称见原页',info[:160]]
    return cards

def rank(title):
    if not re.search('实习|intern',title,re.I):
        return 0
    if re.search(r'大模型|LLM|算法|深度学习|机器学习|多模态|自然语言|NLP|智能语音|计算机视觉|生成式|Agent|RAG',title,re.I):
        return 3
    if re.search(r'AI|人工智能',title,re.I):
        return 2
    if re.search('数据研发|数据分析|数据科学|数据开发',title):
        return 1
    return 0

def fetch():
    OUT.mkdir(exist_ok=True)
    cards, status = {}, []
    now = datetime.now(ZONE)
    for label,url in [('上海首页',HOME),('深度学习实习专题',DEEP)]:
        try:
            with urllib.request.urlopen(url,timeout=14) as r:
                if 'security.html' in r.url:
                    status.append(label+'需验证')
                    continue
                result = parse(r.read(3000000).decode('utf8','replace'))
            cards.update(result)
            status.append(f'{label}读取 {len(result)} 条' if result else label+'无可解析数据')
        except OSError:
            status.append(label+'连接失败')
    chosen = []
    for key in sorted(cards,key=lambda x:rank(cards[x][0]),reverse=True):
        name,firm,info = cards[key]
        if rank(name) and not any(j['公司']==firm and j['岗位']==name for j in chosen):
            chosen.append({'id':key,'岗位':name,'公司':firm,'要求':info,'来源':'本次读取'})
        if len(chosen)>=3:
            break
    live = len(chosen)
    for key,name,firm,info in BACKUP:
        if len(chosen)>=3:
            break
        if not any(j['id']==key or (j['公司']==firm and j['岗位']==name) for j in chosen):
            chosen.append({'id':key,'岗位':name,'公司':firm,'要求':info,'来源':'2026-12-16 快照'})
    data = dict(time=now.strftime('%Y-%m-%d %H:%M'),status='，'.join(status),total=len(cards),live=live,jobs=chosen)
    (OUT/'jobs.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    print('  '+data['status'],flush=True)
    print(f'  实时入选 {live} 个，快照补充 {len(chosen)-live} 个',flush=True)
    return data

if __name__ == '__main__':
    fetch()
