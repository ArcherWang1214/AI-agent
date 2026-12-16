import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import analysis_model
import source
import report
from skills import extract

class Tests(unittest.TestCase):
    def test_restrict_model_evidence(self):
        choices,_=analysis_model.grounded_options('数据研发实习生',['SQL','竞品评测'])
        self.assertEqual(len(choices),1)
        self.assertIn('SQL',choices[0])
        self.assertNotIn('微调',choices[0])

    def test_listing(self):
        page = '''<a class="company-info-top"><h3>Test</h3></a>
        <a href="/job_detail/A_1.html" ka="company_job_1">
        <p class="name">大模型实习生</p><p class="job-text"><span>上海</span><span>硕士</span></p></a>'''
        self.assertEqual(source.parse(page),{'A_1':['大模型实习生','Test','上海 硕士']})
        self.assertEqual(source.parse(page.replace('上海','广州')), {})
        self.assertEqual(source.rank('算法工程师'),0)
        self.assertEqual(source.rank('算法实习生'),3)
        self.assertEqual(source.rank('门店实习生'),0)

    def test_fallback_scoring_and_safety(self):
        with tempfile.TemporaryDirectory() as t, patch.object(source,'OUT',Path(t)), \
            patch.object(report,'OUT',Path(t)),patch.object(analysis_model,'OUT',Path(t)), \
            patch('urllib.request.urlopen',side_effect=TimeoutError):
            data=source.fetch()
            self.assertEqual(data['live'],0)
            self.assertEqual(len(data['jobs']),3)
            response={f'role{i}':dict(score=81,why='<script>',next='练习') for i in range(1,4)}
            response['advice']='模拟'
            with patch.dict(os.environ,ENGINE='test'),patch.object(analysis_model,'codex',return_value=response):
                analysis_model.analyze(data,{'evidence':['SQL']})
                msg,new=report.render(data,set())
                self.assertFalse(new)
                self.assertIn('快照',msg['Subject'])
                self.assertNotIn('<script>',msg.get_body('html').get_content())
                data['jobs'][0]['来源']='本次读取'
                data['live']=1
                _,new=report.render(data,set())
                self.assertEqual(len(new),1)
                self.assertFalse(report.render(data,new)[1])
                response['role2']['score']=150
                with self.assertRaises(ValueError):
                    analysis_model.analyze(data,{'evidence':['SQL']})

if __name__=='__main__':
    unittest.main()

