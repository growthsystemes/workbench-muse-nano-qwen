"""Qwen settings: vendor sampling x system prompt. Reuses the frozen wb2h-v1 harness unchanged."""
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root if (root/'run.py').exists() else root/'workbench-2h-v1'))
import run as x

HIST, MUSE = x.b.SYSTEM, x.b.SYSTEM + ' ' + x.b.GLIMMER_DIRECTIVES
OLD = dict(temperature=1.0, top_p=0.95, top_k=64)
THINK = dict(temperature=1.0, top_p=0.95, top_k=20, min_p=0.0, presence_penalty=0.0, repetition_penalty=1.0)
FAST = dict(temperature=0.7, top_p=0.80, top_k=20, min_p=0.0, presence_penalty=1.5, repetition_penalty=1.0)
FAST0 = {**FAST, 'presence_penalty': 0.0}
ARMS = {
    'high-hist-qwen': (True, HIST, THINK), 'high-muse-qwen': (True, MUSE, THINK),
    'light-hist-qwen': (False, HIST, FAST), 'light-muse-qwen': (False, MUSE, FAST),
    'light-hist-qwen0': (False, HIST, FAST0), 'light-muse-qwen0': (False, MUSE, FAST0),
    'light-hist-old': (False, HIST, OLD), 'light-muse-old': (False, MUSE, OLD),
}


def install(arms):
    """arms: profile name -> ARMS key."""
    def payload(model, profile, prompt, seed):
        thinking, system, sampling = ARMS[arms[profile]]
        return dict(model=model, messages=[dict(role='system', content=system), dict(role='user', content=prompt)],
                    seed=seed, stream=False, **sampling, **x.b.reasoning_controls(model, thinking))
    x.payload = payload
    x.SYSTEM = {p: ARMS[a][1] for p, a in arms.items()}
    x.SAMPLING = {p: ARMS[a][2] for p, a in arms.items()}
