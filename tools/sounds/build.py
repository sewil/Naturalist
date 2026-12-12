"""Builds the animal sounds from public-domain and CC0 recordings (see sources.py).

    python tools/sounds/build.py            download what's missing, then cut and encode every sound
    python tools/sounds/build.py --offline  use only recordings already downloaded

Needs ffmpeg with libvorbis (on PATH, or set FFMPEG). Recordings are kept in build/sound-sources with a note of
where each came from and its licence; the sounds go to assets/naturalist/sounds/<event>/<n>.ogg, and CREDITS-SOUNDS.md
lists the sources. Run tools/generate_assets.py afterwards to point sounds.json at them.

Each piece is found by loudness: the recording is split where it is quiet, and the loudest calls are kept, padded,
faded, high-passed, shifted in pitch (by speed, as Minecraft does), and peak-normalised.
"""
import array
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sources import AUTHORS, RECIPES, SOURCES  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CACHE = os.path.join(ROOT, 'build', 'sound-sources')
OUT = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'naturalist', 'sounds')
CREDITS = os.path.join(ROOT, 'CREDITS-SOUNDS.md')
UA = {'User-Agent': 'Naturalist-1.16.5-sound-build/1.0 (https://github.com/sewil/Naturalist; one-off download of a few files)'}
RATE = 44100
AN_RATE = 11025      # analysis rate
FRAME = 0.01         # analysis frame, seconds


def ffmpeg():
    exe = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    if not exe:
        sys.exit('ffmpeg not found: put it on PATH or set FFMPEG')
    return exe


def fetch(url):
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            time.sleep(20 * (attempt + 1))    # Wikimedia limits how fast files can be fetched


# ---------------------------------------------------------------- download, checking the licence

def download(key):
    kind, name = key.split(':', 1)
    path = os.path.join(CACHE, key.replace(':', '_'))
    if os.path.exists(path) and os.path.exists(path + '.json'):
        return path
    os.makedirs(CACHE, exist_ok=True)
    if kind == 'bsb':
        page = 'https://bigsoundbank.com/' + SOURCES[key]
        text = fetch(page).decode('utf-8', 'replace')
        if 'CC0 (public domain)' not in text:
            sys.exit(f'{key}: {page} does not say CC0')
        title = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
        meta = dict(url=None, page=page, licence='CC0',
                    title=re.sub('<[^>]+>', '', title.group(1)).strip() if title else name,
                    author='Joseph Sardin, BigSoundBank')
    else:
        file = SOURCES[key]
        q = dict(action='query', titles='File:' + file, prop='imageinfo', iiprop='extmetadata|url', format='json')
        d = json.loads(fetch('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q)))
        ii = next(iter(d['query']['pages'].values()))['imageinfo'][0]
        m = ii['extmetadata']
        lic = m.get('LicenseShortName', {}).get('value', '')
        if lic not in ('Public domain', 'CC0'):
            sys.exit(f'{key}: licence on Commons is {lic!r}')
        artist = re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', ''))).strip()
        meta = dict(url=ii['url'], page=ii['descriptionurl'], licence=lic, title=file, author=artist)
    if kind == 'bsb':   # lossless where there is one; older sounds only have MP3
        for url in (f'https://bigsoundbank.com/UPLOAD/flac/{name}.flac', f'https://bigsoundbank.com/UPLOAD/mp3/{name}.mp3'):
            try:
                data = fetch(url)
                meta['url'] = url
                break
            except urllib.error.HTTPError:
                continue
        else:
            sys.exit(f'{key}: no FLAC or MP3 to download')
    else:
        data = fetch(meta['url'])
    with open(path, 'wb') as f:
        f.write(data)
    with open(path + '.json', 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)
    print(f'  downloaded {key} ({len(data) // 1024} KB, {meta["licence"]})')
    return path


# ---------------------------------------------------------------- audio

def decode(path, rate, extra=None, before=None):
    cmd = [ffmpeg(), '-v', 'error'] + (before or []) + ['-i', path]
    if extra:
        cmd += extra
    cmd += ['-ac', '1', '-ar', str(rate), '-f', 's16le', '-']
    a = array.array('h')
    a.frombytes(subprocess.run(cmd, check=True, capture_output=True).stdout)
    return a


def loudness(samples, rate):
    """dB per FRAME."""
    import math
    n = max(1, int(rate * FRAME))
    out = []
    for i in range(0, len(samples) - n + 1, n):
        s = 0
        for v in samples[i:i + n]:
            s += v * v
        out.append(10 * math.log10(s / n + 1e-9) - 90.3)
    return out


def segments(db, r):
    """Loud stretches, as (start, end, score) in seconds, loudest first."""
    if r['span']:
        a, b = int(r['span'][0] / FRAME), int(r['span'][1] / FRAME)
        offset, db = a, db[a:b]
    else:
        offset = 0
    srt = sorted(db)
    floor, peak = srt[int(len(srt) * 0.2)], srt[int(len(srt) * 0.995)]
    thr = floor + max(6.0, 0.5 * (peak - floor))
    gap = int(r['gap'] / FRAME)
    runs, start, quiet = [], None, 0
    for i, v in enumerate(db + [-200.0] * (gap + 1)):
        if v >= thr:
            if start is None:
                start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet > gap:
                runs.append((start, i - quiet + 1))
                start, quiet = None, 0
    padded = []
    for a, b in runs:
        a2, b2 = max(0, a - 4), min(len(db), b + 12)        # 40 ms before, 120 ms of tail
        if padded and a2 <= padded[-1][1]:                  # padding made them touch: one call
            padded[-1] = (padded[-1][0], b2)
        else:
            padded.append((a2, b2))
    out = []
    for a2, b2 in padded:
        if (b2 - a2) * FRAME < r['min_len']:
            continue
        if (b2 - a2) * FRAME > r['max_len']:
            b2 = a2 + int(r['max_len'] / FRAME)
        part = sorted(db[a2:b2])
        score = part[int(len(part) * 0.8)] - floor           # how far it stands out from the background
        out.append(((a2 + offset) * FRAME, (b2 + offset) * FRAME, score))
    return sorted(out, key=lambda s: -s[2])


def render(src, start, end, r, dest):
    p = r['pitch']
    dur = (end - start) / p
    fade = min(r['fade'], dur / 3)
    filt = (f"aresample={RATE},highpass=f={r['highpass']},asetrate={int(RATE * p)},aresample={RATE},"
            f"afade=t=in:d=0.01,afade=t=out:st={dur - fade:.3f}:d={fade:.3f}")
    # cut the input before filtering: the pitch change also changes the timeline
    pcm = decode(src, RATE, ['-af', filt], before=['-ss', f'{start:.3f}', '-t', f'{end - start:.3f}'])
    peak = max(1, max(abs(v) for v in pcm))
    import math
    gain = -1.0 - (20 * math.log10(peak / 32767)) + r['gain']    # peak at -1 dB, then the recipe's gain
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    subprocess.run([ffmpeg(), '-v', 'error', '-y', '-f', 's16le', '-ar', str(RATE), '-ac', '1', '-i', '-',
                    '-af', f'volume={gain:.2f}dB', '-c:a', 'libvorbis', '-q:a', '5', dest],
                   input=pcm.tobytes(), check=True)
    return dur


def main():
    offline = '--offline' in sys.argv
    print('recordings:')
    paths = {}
    for key in sorted({c['src'] for cuts in RECIPES.values() for c in cuts}):
        path = os.path.join(CACHE, key.replace(':', '_'))
        paths[key] = path if offline else download(key)
        if not os.path.exists(path):
            sys.exit(f'{key} is not downloaded')
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    analysed, used, report = {}, set(), []
    for event, cuts in sorted(RECIPES.items()):
        n = 0
        for r in cuts:
            src = paths[r['src']]
            if src not in analysed:
                analysed[src] = loudness(decode(src, AN_RATE), AN_RATE)
            segs = segments(analysed[src], r)[:r['k']]
            if not segs:
                print(f'  {event}: nothing found in {r["src"]}')
            for start, end, score in sorted(segs):
                n += 1
                dur = render(src, start, end, r, os.path.join(OUT, event, f'{n}.ogg'))
                report.append(f'{event}/{n}: {r["src"]} {start:.2f}-{end:.2f}s x{r["pitch"]} -> {dur:.2f}s (+{score:.0f} dB)')
            used.add(r['src'])
        if not n:
            sys.exit(f'{event}: no sound was cut')
    with open(os.path.join(CACHE, 'cuts.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(report) + '\n')
    write_credits(used)
    print(f'{len(report)} sounds for {len(RECIPES)} events in {OUT}; cuts listed in {os.path.join(CACHE, "cuts.txt")}')


def write_credits(used):
    lines = ['# Sound credits', '',
             'The animal sounds in `src/main/resources/assets/naturalist/sounds` are cut from these recordings, all '
             'public domain or CC0, by `tools/sounds/build.py` (which recipe uses which is in `tools/sounds/sources.py`). '
             'None of them are Naturalist\'s own sounds. Sounds not listed here play vanilla Minecraft sounds.', '']
    for key in sorted(used):
        with open(os.path.join(CACHE, key.replace(':', '_')) + '.json', encoding='utf-8') as f:
            m = json.load(f)
        author = AUTHORS.get(key) or html.unescape(m['author']) or 'unknown'
        lines.append(f'- {m["title"]} — {author}, {m["licence"]}: {m["page"]}')
    with open(CREDITS, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
