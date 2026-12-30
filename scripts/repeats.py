"""Summarize variation without pooling seeds, profiles or load levels."""
import json
import sys
from pathlib import Path
from statistics import median

from export_site import load_window, require, serialize


def dispersion(paths):
    conditions, observations = set(), {}
    for path in paths:
        meta, rows, config, audit = load_window(path)
        require(meta['series']=='quality' and meta['passes']==1 and not meta['stream'], 'Single quality passes only')
        conditions.add((config['id'], meta['workers'], meta['seeds'][0], meta['taskSeconds'],
                        json.dumps(meta['metadata'],sort_keys=True)))
        require(len(conditions)==1, 'Different configurations, conditions or seeds')
        require(meta['windowId'] not in observations, 'Repeated window')
        observations[meta['windowId']] = dict(successes=config['successes'], p50=config['latencyMs']['p50'],
            p95=config['latencyMs']['p95'], wh=audit['wh'], kWhPerMillion=config['energy']['measurement']['kWhPerMillion'])
    require(len(observations)>1, 'Two or more independent windows required')
    def describe(k):
        values = [row[k] for row in observations.values()]
        return dict(min=min(values),median=median(values),max=max(values))
    return dict(id=config['id'], seed=meta['seeds'][0], repetitions=len(observations),
                measures={k:describe(k) for k in next(iter(observations.values()))})


if __name__ == '__main__':
    print(serialize(dispersion(map(Path,sys.argv[1:]))))
