"""Full wb2h run with the settings kept after the pilot (choix.json). Same tasks, schedule, limits and scoring."""
import json
from pathlib import Path
import reglages as g

if __name__ == '__main__':
    g.install(json.loads(Path(__file__).with_name('choix.json').read_text()))
    g.x.run()
