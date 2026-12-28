"""Build the documentary from its editable source on Windows."""
from pathlib import Path
import argparse
import subprocess
import sys

root = Path(__file__).resolve().parent
project = root / 'Recut'
def run(script, *args):
    subprocess.run([sys.executable, '-X', 'utf8', str(script), *args], cwd=project, check=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audio-only', action='store_true')
    parser.add_argument('--keep-audio', action='store_true', help='Use existing audio and subtitles')
    args = parser.parse_args()
    for folder in ['audio','sequence','edit','subtitles']:
        (project / folder).mkdir(exist_ok=True)
    if not args.keep_audio:
        run(root / 'restore.py','--only','audio')
        for script in ['scripts/voice.py','scripts/mix.py','audio_edit.py']:
            run(script)
    if not args.audio_only:
        for script in ['scripts/cut.py','scripts/finish.py','scripts/verify.py','audit.py']:
            run(script)
