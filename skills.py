"""Extract only pre-defined evidence tags. Never export full document text."""
import json
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
PRIVATE = ROOT / '.private'
TAGS = {
    'SQL': 'SQL', 'Tableau': 'Tableau', 'Excel': 'Excel', 'AB实验': 'AB 实验数据回收与复盘',
    'Python': 'Python 基础语法', 'C++': 'C++ 基础语法', '竞品评测': '竞品评测',
    '墨刀': '产品原型设计', '标签体系': '用户反馈分析与标签体系',
    '财务分析': '财务分析', 'AI工具': '使用 AI 工具分析反馈', '硕士': '硕士阶段',
}
def extract(file):
    with ZipFile(file) as z:
        tree = ET.fromstring(z.read('word/document.xml'))
    text = ''.join(n.text or '' for n in tree.iter() if n.tag.endswith('}t')).replace(' ', '')
    return {'evidence': [v for k,v in TAGS.items() if k in text],
            'goals': ['上海实习','大模型应用与算法','AI 产品','数据研发'],
            'learning': ['AI','GitHub','Vercel'], 'unknown':['深度学习框架实战','模型微调经验','每周出勤']}
if __name__ == '__main__':
    import sys
    doc = Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Desktop/RESUME/简历 第四版.docx'
    data = extract(doc)
    PRIVATE.mkdir(exist_ok=True)
    (PRIVATE/'skills.json').write_text(json.dumps(data, ensure_ascii=False, indent=2),encoding='utf8')
    print('技能地图已生成', '、'.join(data['evidence']))
