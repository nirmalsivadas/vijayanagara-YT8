"""Reassemble the distributed MP4 and audio recordings with Python's standard library."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import os
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent

def digest(path):
    with path.open('rb') as f:
        h = sha256()
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
        return h.hexdigest()

def restore(name, spec):
    dest = ROOT / name
    if dest.exists():
        if digest(dest) != spec['sha256']:
            raise FileExistsError(f'Modified file at {dest}. Move it aside before restoring.')
        print('Verified', name)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False, suffix='.tmp') as temp:
        tmp = Path(temp.name)
    try:
        with tmp.open('wb') as f:
            for part in spec['parts']:
                with (ROOT / part).open('rb') as src:
                    shutil.copyfileobj(src, f)
        if tmp.stat().st_size != spec['size'] or digest(tmp) != spec['sha256']:
            raise ValueError(f'Checksum mismatch for {name}. Check the files in media.')
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)
    print('Restored and verified', name)

if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--only', choices=['movie', 'audio'])
    args = arg.parse_args()
    manifest = json.loads((ROOT / 'media/manifest.json').read_text(encoding='utf-8'))
    for path, record in manifest.items():
        kind = 'movie' if path.endswith('.mp4') else 'audio'
        if not args.only or kind == args.only:
            restore(path, record)
