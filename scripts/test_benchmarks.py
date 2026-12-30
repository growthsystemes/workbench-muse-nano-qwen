"""Offline acceptance checks, including an optional full fake-server run."""
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import export_site as site
import window
import capacity
import repeats


class Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.audit = site.historical()

    def test_reference(self):
        rows = self.data['configurations']
        self.assertEqual([(r['successes'], r['successesByDeadlineMs']['20000'], r['wrongChanges'],
                           r['latencyMs']['p50'], round(r['latencyMs']['p95']/1000,1), r['outputTokens']) for r in rows],
                         [(490,442,27,9931.5,32.3,341904), (481,75,34,48154,268.2,2732786),
                          (481,262,31,20030.5,103.9,758343), (488,37,32,56502,451.8,3224434),
                          (479,126,20,35692.5,235.5,1490842), (403,369,80,8592.5,25.5,209888)])
        for r in rows:
            self.assertIsNone(r['cachedTokens'])
            self.assertEqual(sum(d['successes'] for d in r['byDomain'].values()),r['successes'])
            points = list(r['successesByDeadlineMs'].values())
            self.assertEqual(points, sorted(points))
            self.assertLessEqual(max(points),r['successes'])
        self.assertEqual(len(self.data['duels']),15)
        for d in self.data['duels']:
            counts = [d[k] for k in ('onlyA','onlyB','both','neither')]
            self.assertEqual(sum(counts),530)
            if (d['a'],d['b']) == ('muse-light','qwen-on'):
                self.assertEqual(counts,[27,16,463,24])
        self.assertEqual([round(x['measurement']['kWhPerMillion'],5) for x in self.data['modelEnergy']],
                         [.13697,.15239,.16498])
        self.assertEqual(self.audit['nano']['repeats1051']['light']['n'],137)

    def test_meter(self):
        def sample(t, j, tokens):
            return dict(seconde=t, energie_j=j, puissance_w=100, tokens_generes=tokens,
                        requetes_en_cours=0, requetes_en_attente=0)
        a,b,c = sample(0,100,10),sample(1,200,12),sample(3,400,20)
        meter = site.energie.meter
        result = meter([a,b,c],3,closed=True)
        self.assertEqual(result['measurement']['generatedTokens'],10)
        self.assertAlmostEqual(result['measurement']['wh'],result['integratedWh'])
        for bad in ([], [b,c], [a,b], [a,dict(b,energie_j=1),c], [a,dict(c,tokens_generes=10)],
                    [a,dict(c,requetes_en_cours=1)], [a,dict(c,energie_j=None)]):
            self.assertIsNone(meter(bad,3,closed=True)['measurement'])

    def test_load_and_repetitions(self):
        meta = dict(series='load', seeds=[42], passes=1, stream=True, metadata={}, taskSeconds=100)
        cfg = dict(id='muse-light',successes=500,latencyMs=dict(p50=1,p95=2),
                   energy=dict(measurement=dict(kWhPerMillion=0.1)))
        def fake(path):
            n = int(path.name)
            point = dict(workers=n,achieved=n,successes=500,tasks=530,within20=480,errors=0,
                         userMs=dict(p95=n*1000),tokensPerSecond=n*50,wh=n)
            return dict(meta,windowId=str(n),workers=n if meta['stream'] else 15),[],cfg,point
        policy = dict(minSuccess=.9,minWithin20=.8,maxError=.01,stableSeconds=20,maxRelativeDrift=.1,maxP95Ms=4000)
        with tempfile.TemporaryDirectory() as folder, patch.object(capacity,'load_window',fake):
            paths = [Path(folder)/str(i) for i in [1,5,10]]
            for path in paths:
                path.mkdir()
                (path/'gpu.csv').write_text('seconde,tokens_generes'+''.join(f'\n{i*15},{i*200}' for i in range(5)))
            report = capacity.series(paths[:2],policy)
            self.assertEqual(report['capacity'],1)
            self.assertIn('<svg',capacity.graph(report['loadPoints'],None,'P95'))
            with self.assertRaises(ValueError):
                capacity.series(paths,policy)
            meta.update(series='quality',stream=False)
            with patch.object(repeats,'load_window',fake):
                self.assertEqual(repeats.dispersion(paths)['measures']['wh']['median'],5)

    def test_incomplete(self):
        rows = [t for t in site.complements.load('muse') if t['profile']=='light' and t['seed']==42]
        for bad in (rows[:-1], rows[:-1]+[rows[0]]):
            with self.assertRaises(ValueError):
                site.matched(bad)
        self.assertEqual(len(site.matched(rows[::-1])),530)
        fail = dict(rows[0],ok=False,state=False)
        self.assertIsNone(site.score([fail])['tokens_per_success'])
        self.assertIsNone(site.score([fail])['successLatencyMs'])

    def test_stream(self):
        chunks = [dict(choices=[dict(delta={'reasoning':'hidden'})]),
                  dict(choices=[dict(delta={'content':'ok'},finish_reason='stop')]),
                  dict(choices=[],usage={'completion_tokens':2},model='model')]
        raw = ''.join('data: '+json.dumps(c)+'\n' for c in chunks)+'data: [DONE]\n'
        event = dict(firstTokenMs=None,firstVisibleMs=None,requestId='test')
        with patch.object(window,'urlopen',return_value=io.BytesIO(raw.encode())):
            reply = window.stream('http://localhost',{},5,event,window.time.monotonic())
        self.assertLessEqual(event['firstTokenMs'],event['firstVisibleMs'])
        self.assertEqual(reply['choices'][0]['message']['content'],'ok')
        self.assertNotIn('hidden',str(event))

    @unittest.skipUnless(os.getenv('HARNESS_ROOT'), 'Requires patched harness and WorkBench cache')
    def test_fake_server(self):
        import run
        def fake(url,body,key,timeout):
            if url.endswith('/models'):
                return {'data':[dict(id=run.MODEL,root=run.MODEL)]}
            return dict(model=run.MODEL,system_fingerprint='fake',usage=dict(prompt_tokens=5,completion_tokens=2),
                        choices=[dict(message=dict(content='FINAL: "done"'),finish_reason='stop')])
        def sample(_):
            path = run.DEST/'requests.jsonl'
            count = len(path.read_text().splitlines())
            return dict.fromkeys(window.FIELDS,0) | dict(energie_j=count,puissance_w=50,tokens_generes=2*count,
                                                        tokens_entree=5*count,requetes=count)
        with tempfile.TemporaryDirectory() as folder:
            metadata = Path(folder)/'meta.json'
            metadata.write_text(json.dumps(dict(revision='fake',quantization='fake',tokenizer='fake',
                chatTemplate='fake',engine='fake',speculative=False,cache='warm',gpu='RTX PRO 6000 Blackwell',
                memoryMiB=1,powerLimitW=450,driver='test',reservedMiB=1)))
            with patch.dict(os.environ, TARGET='muse', PROFILE='light', RUN_ID='test', URL='http://localhost',
                            CACHE_DIR=str(run.ROOT/'.cache'), RESULTS_DIR=folder, BENCH_METADATA=str(metadata),
                            BENCH_SAMPLE='fake', ASSETS_SHA='offline'), patch.object(run.b,'request_json',fake), \
                    patch.object(window,'snapshot',sample):
                run.run()
            base = Path(folder)/'test'
            _, rows, config, audit = site.load_window(base)
            self.assertEqual(len(rows),530)
            self.assertEqual(config['calls'],530)
            self.assertEqual(config['outputTokens'],1060)
            self.assertIsNone(audit['firstTokenMs'])
            with self.assertRaises(ValueError):
                site.isolated([base]*6, '2026-12-30')
            if os.getenv('CHECK_ALL_PROFILES'):
                from qwen import reglages
                paths = [base]
                for model,profile in [('muse','high'), ('nano','light'), ('nano','high'), ('qwen','high'), ('qwen','light')]:
                    if model == 'qwen':
                        reglages.install(json.loads((site.ROOT/'protocol/qwen/choix.json').read_text()))
                    path = Path(folder)/(model+profile)
                    with patch.dict(os.environ, TARGET=model, PROFILE=profile, RUN_ID=path.name, URL='http://localhost',
                                    CACHE_DIR=str(run.ROOT/'.cache'), RESULTS_DIR=folder, BENCH_METADATA=str(metadata),
                                    BENCH_SAMPLE='fake', ASSETS_SHA='offline'), patch.object(run.b,'request_json',fake), \
                            patch.object(window,'snapshot',sample):
                        run.run()
                    paths.append(path)
                data, audit = site.isolated(paths,site.date.today().isoformat())
                self.assertEqual(len(data['duels']),15)
                self.assertEqual(len(audit),6)
                self.assertEqual(data['modelEnergy'],[])
                for c in data['configurations']:
                    self.assertEqual(c['energy']['scope'],'isolated')
                    self.assertEqual(c['energy']['measurement']['generatedTokens'],1060)
                    self.assertEqual(c['energy']['whPer1000'][0],c['energy']['whPer1000'][1])


if __name__ == '__main__':
    unittest.main()
