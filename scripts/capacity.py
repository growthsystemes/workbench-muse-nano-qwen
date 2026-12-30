"""Private reports for comparable closed windows. No inference or network access."""
import argparse
import csv
import json
from pathlib import Path
from statistics import median

from export_site import load_window, require, serialize
from window import LEVELS


def series(paths, policy):
    points, conditions = [], set()
    for path in paths:
        meta, _, config, point = load_window(path)
        require(meta['series'] == 'load' and meta['seeds'] == [42], 'Load runs only, one seed-42 pass')
        conditions.add((config['id'], meta['stream'], meta['taskSeconds'], json.dumps(meta['metadata'],sort_keys=True)))
        require(len(conditions)==1, 'Mixed conditions')
        require(len(points)<len(LEVELS) and meta['workers']==LEVELS[len(points)], 'Missing or repeated load level')
        require(not points or points[-1]['accepted'], 'Stop after first rejected level')
        # Evaluate stability away from ramp-up and drain. Use actual counter intervals.
        with (path/'gpu.csv').open() as f:
            samples = list(csv.DictReader(f))[1:-1]
        rates = [(float(b['tokens_generes'])-float(a['tokens_generes']))/(float(b['seconde'])-float(a['seconde']))
                 for a,b in zip(samples,samples[1:])]
        stable = bool(rates and median(rates)>0 and
                      float(samples[-1]['seconde'])-float(samples[0]['seconde']) >= policy['stableSeconds'] and
                      max(abs(v/median(rates)-1) for v in rates) <= policy['maxRelativeDrift'])
        point['stable'] = stable
        point['accepted'] = (stable and point['achieved']==point['workers']
                             and point['successes']/point['tasks'] >= policy['minSuccess']
                             and point['within20']/point['tasks'] >= policy['minWithin20']
                             and point['errors']/point['tasks'] <= policy['maxError']
                             and point['userMs']['p95'] <= policy['maxP95Ms'])
        points.append(point)
    return dict(loadPoints=points, capacity=max((p['workers'] for p in points if p['accepted']),default=None),
                policy=policy)


def graph(points, key, label):
    values = [p[key] if key else p['userMs']['p95']/1000 for p in points]
    ceiling = max(values) or 1
    marks, coords = [], []
    for p,v in zip(points,values):
        x,y = 40+p['workers']*7, 265-215*v/ceiling
        coords.append(f'{x},{y}')
        color = '#117869' if p['accepted'] else '#b33d21'
        marks.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"><title>{v:.2f}</title></circle>'
                     f'<text x="{x}" y="286" text-anchor="middle">{p["workers"]}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 790 320"><rect width="100%" height="100%" fill="white"/>'
            f'<text x="40" y="23">{label} · maximum {ceiling:.2f}</text>'
            '<path d="M40 50V265H750" stroke="#333" fill="none"/>'
            f'<polyline points="{" ".join(coords)}" stroke="#316d94" fill="none"/>'
            + ''.join(marks)+'<text x="265" y="312">Tâches simultanées demandées</text></svg>')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('paths',nargs='+',type=Path)
    parser.add_argument('--policy',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    policy = json.loads(args.policy.read_text())
    require(all(0 <= policy[k] <= 1 for k in ('minSuccess','minWithin20','maxError','maxRelativeDrift'))
            and policy['maxP95Ms'] > 0 and policy['stableSeconds'] > 0, 'Invalid load policy')
    report = series(args.paths,policy)
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'capacity.json').write_text(serialize(report))
    for filename,key,label in [('throughput','tokensPerSecond','Tokens générés/s'), ('p95',None,'P95 utilisateur (s)')]:
        (args.output/(filename+'.svg')).write_text(graph(report['loadPoints'],key,label))
    print('Highest accepted concurrency:', report['capacity'])
