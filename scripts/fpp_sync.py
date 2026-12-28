#!/usr/bin/env python3
"""Make an FPP player hold exactly what the site has: every sequence, soundtrack and spoken intro from a build,
and playlists for each of the site's playlists, with and without intros. Over FPP's own API (no SSH).

    uv run python -m pixelhome build                      # writes dist/ (sync reads dist/data/catalog.json)
    python3 scripts/fpp_sync.py                           # show the plan
    python3 scripts/fpp_sync.py --apply                   # do it

For each playlist on the site (an occasion's own, or one under it: Nightmare, each Ring opera) it writes:

    "<Label> Music"             the shows with their soundtracks
    "<Label> Music wIntros"     each show after its spoken intro
    "<Label> Loops"             its ambient loops (all night, or all day for Daytime), if it has any

and from the home's show times (dist/data/<home>/schedule.json, from homes/<home>/schedule.py) a playlist for each
kind of night ("Halloween + Nightmare Night (10 sets)": each set's wIntros playlist, the intermissions between, and a
set's opener show after its intro, which names the night: "... Night (3 sets) with HN01") and
FPP's whole schedule: every day and night still to come, the daytime loops, the evening loops until the first show,
the night's playlist at its published time, and the loops again until the next morning.

A playlist that already exists keeps its order (items still on the site stay where they are, new ones go at the
end), so a hand-arranged running order survives a sync. Files are uploaded when missing or changed: a different
size, or different contents by the SHA-256 recorded in uploads/pixelhome-sync.json on the player at the last upload
(a re-rendered soundtrack is the same size; with no record, a file is uploaded once and recorded).
Then everything else goes: sequences, music and playlists the site doesn't have, and any schedule entry that isn't
one of the home's nights. The sequence and song
FPP is playing right now are never overwritten or deleted; the next sync catches up with them.
"""
import argparse, datetime as dt, hashlib, json, os, sys, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
q = urllib.parse.quote
MANIFEST = 'pixelhome-sync.json'        # in FPP's uploads/: {"<dir>/<name>": sha256 of the file last uploaded}


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


class FPP:
    def __init__(self, host):
        self.base = f'http://{host}/api/'

    def call(self, method, path, data=None, ctype='application/json'):
        body = data if isinstance(data, (bytes, type(None))) else json.dumps(data).encode()
        req = urllib.request.Request(self.base + path, data=body, method=method)
        if body is not None:
            req.add_header('Content-Type', ctype)
        with urllib.request.urlopen(req, timeout=600) as r:
            raw = r.read()
        try:
            return json.loads(raw)
        except ValueError:
            return raw

    def get(self, path):
        return self.call('GET', path)


def wanted(dist, home):
    """From the build's catalog: files {dir: {name: local path}} and playlists [(name, desc, items)]."""
    cat = json.load(open(os.path.join(dist, 'data', 'catalog.json')))
    seqs = [m for h in cat['homes'] if h['id'] == home for m in h['sequences']]
    files = {'sequences': {}, 'music': {}}
    for m in seqs:
        files['sequences'][m['fseqName']] = os.path.join(dist, m['fseq'])
        if m.get('audio'):
            files['music'][m['audioName']] = os.path.join(dist, m['audio'])
        if m.get('intro'):
            files['sequences'][m['introName'] + '.fseq'] = os.path.join(dist, m['intro'])
            files['music'][m['introName'] + '.mp3'] = os.path.join(dist, m['introAudio'])

    def item(seq, song, seconds):
        it = dict(type='both' if song else 'sequence', enabled=1, playOnce=0, sequenceName=seq)
        if song:
            it.update(mediaName=song, videoOut='--Default--')
        it.update(timecode='Default', duration=int(round(seconds)))
        return it

    def show(m):
        return item(m['fseqName'], m.get('audioName'), m['seconds'])

    def intro(m):
        return [item(m['introName'] + '.fseq', m['introName'] + '.mp3', m['introFrames'] / m['fps'])] if m.get('intro') else []

    lists = []
    for m in seqs:
        if m['kind'] == 'intermission':
            files['sequences'][m['fseqName']] = os.path.join(dist, m['fseq'])
    for o in cat['occasions']:
        for p in o['playlists']:
            mine = [m for m in seqs if m['playlist'] == p['id']]
            shows = [m for m in mine if m['kind'] == 'show']
            loops = [m for m in mine if m['kind'] == 'ambient']
            label = p['label']
            if shows:
                lists.append((f'{label} Music', f'{label}: the shows with their soundtracks', [show(m) for m in shows]))
                if any(m.get('intro') for m in shows):
                    lists.append((f'{label} Music wIntros', f'{label}: each show after its spoken intro',
                                  [x for m in shows for x in intro(m) + [show(m)]]))
            if loops:
                lists.append((f'{label} Loops', f'{label}: the ambient loops with their soundtracks',
                              [show(m) for m in loops]))
    sched = os.path.join(dist, 'data', home, 'schedule.json')
    return files, lists, (json.load(open(sched)) if os.path.exists(sched) else None), {m['fseqName']: m for m in seqs}


def night_playlist(blocks, by_name, names):
    """(name, description, items) of the FPP playlist that plays these blocks one after another."""
    sets = [b for b in blocks if b['kind'] == 'set']
    count = sum(b.get('plays', 1) for b in sets)
    labels = list(dict.fromkeys(b['label'] for b in sets))
    openers = list(dict.fromkeys(by_name[b['fseqName']]['code'] for b in blocks if b['kind'] == 'show'))
    name = (f"{' + '.join(labels)} Night ({count} set{'s' * (count != 1)})"
            + (f" with {' '.join(openers)}" if openers else '')) if sets else f"On the Clock {' '.join(openers)}"
    items = []
    for b in blocks:
        if b['kind'] == 'show':                 # a set's opener: the one show, after its spoken intro
            m = by_name[b['fseqName']]
            if m.get('intro'):
                items.append(dict(type='both', enabled=1, playOnce=0, sequenceName=m['introName'] + '.fseq',
                                  mediaName=m['introName'] + '.mp3', videoOut='--Default--', timecode='Default',
                                  duration=int(round(m['introFrames'] / m['fps']))))
            items.append(dict(type='both' if m.get('audioName') else 'sequence', enabled=1, playOnce=0,
                              sequenceName=m['fseqName'], **({'mediaName': m['audioName'], 'videoOut': '--Default--'}
                                                           if m.get('audioName') else {}),
                              timecode='Default', duration=int(round(m['seconds']))))
        elif b['kind'] == 'set':
            with_intros = f"{b['label']} Music wIntros"
            items += [dict(type='playlist', enabled=1, playOnce=0,
                           name=with_intros if with_intros in names else f"{b['label']} Music") for _ in range(b.get('plays', 1))]
        else:
            m = by_name[b['fseqName']]
            items.append(dict(type='both' if m.get('audioName') else 'sequence', enabled=1, playOnce=0,
                              sequenceName=m['fseqName'], **({'mediaName': m['audioName'], 'videoOut': '--Default--'}
                                                           if m.get('audioName') else {}),
                              timecode='Default', duration=int(round(m['seconds']))))
    return name, f"{' and '.join(labels)} taking turns, intermissions between" if sets else 'One show, on the clock', items


def nights(sched, by_name, now, names):
    """Night playlists [(name, desc, items)] and FPP schedule entries for every night not over yet."""
    lists, entries = {}, []
    t = lambda iso: dt.datetime.fromisoformat(iso)
    hms = lambda d: d.strftime('%H:%M:%S')

    def entry(playlist, start, end, repeat, stop):
        return dict(enabled=1, sequence=0, playlist=playlist, day=7, startTime=hms(start), startTimeOffset=0,
                    endTime=hms(end), endTimeOffset=0, repeat=repeat, startDate=start.date().isoformat(),
                    endDate=start.date().isoformat(), stopType=stop)

    for n in sched['nights']:
        on, off = t(n['lightsOn']), t(n['lightsOff'])
        if off <= now:
            continue
        late = f"{n['late']['label']} Loops"
        entries.append(entry(f"{n['day']['label']} Loops", t(n['dayStart']), on, 1, 1))
        if not n['blocks']:
            entries.append(entry(late, on, off, 1, 0))
            continue
        # A block on the clock (the midnight countdown) starts a playlist of its own, so FPP's scheduler starts it on the
        # second; the late loops fill any gap before it. Everything else plays straight through.
        parts = []
        for b in n['blocks']:
            if not parts or b.get('clock'):
                parts.append([])
            parts[-1].append(b)
        at = on
        for i, part in enumerate(parts):
            b0, b1 = t(part[0]['start']), t(part[-1]['end'])
            nxt = t(parts[i + 1][0]['start']) if i + 1 < len(parts) else None
            end = b1.replace(second=0) + dt.timedelta(minutes=1)
            if nxt and end > nxt:
                end = nxt
            name, desc, items = night_playlist(part, by_name, names)
            base, k = name, 1
            while name in lists and lists[name][2] != items:        # the same sets in another order, on another night
                k += 1
                name = f'{base} {k}'
            lists[name] = (name, desc, items)
            if at < b0:
                entries.append(entry(late, at, b0, 1, 1 if i == 0 or part[0].get('clock') else 0))   # hard stop: on the minute
            entries.append(entry(name, b0, end, 0, 1 if end == nxt else 0))
            at = end
        entries.append(entry(late, at, off, 1, 0))
    return list(lists.values()), entries


def keep_order(items, old):
    """items in the order of the existing playlist old (pairs of intro and show stay together), new ones last."""
    if not old:
        return items
    rank = {it.get('sequenceName'): i for i, it in enumerate(old.get('mainPlaylist', []))}
    groups, cur = [], []
    for it in items:                            # an intro and the show after it travel as one
        cur.append(it)
        if not it['sequenceName'].endswith(' intro.fseq'):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    known = [g for g in groups if g[-1]['sequenceName'] in rank]
    new = [g for g in groups if g[-1]['sequenceName'] not in rank]
    known.sort(key=lambda g: rank[g[-1]['sequenceName']])
    return [it for g in known + new for it in g]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--fpp', default='fpp2.local')
    ap.add_argument('--home', default='cjimti')
    ap.add_argument('--dist', default=os.path.join(ROOT, 'dist'))
    ap.add_argument('--apply', action='store_true', help='make the changes (default: print the plan)')
    ap.add_argument('--only', metavar='CODES', help='just upload changed files whose names start with one of these, e.g. CH,MS: '
                    'for a night that is already playing. Playlists, schedule and deletions wait for a full sync')
    a = ap.parse_args()
    fpp = FPP(a.fpp)
    files, lists, sched, by_name = wanted(a.dist, a.home)
    night_lists, new_sched = nights(sched, by_name, dt.datetime.now().astimezone(), {n for n, _, _ in lists}) if sched else ([], None)
    have = {d: {f['name']: f['sizeBytes'] for f in fpp.get(f'files/{d}')['files']} for d in files}
    try:
        sums = fpp.get(f'file/uploads/{MANIFEST}')
        sums = sums if isinstance(sums, dict) else {}
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        sums = {}
    local = {f'{d}/{n}': sha256(p) for d in files for n, p in files[d].items()}
    status = fpp.get('fppd/status')
    playing = {status.get('current_sequence', ''), status.get('current_song', '')}

    upload = [(d, n, p) for d in files for n, p in sorted(files[d].items())
              if (have[d].get(n) != os.path.getsize(p) or sums.get(f'{d}/{n}') != local[f'{d}/{n}'])
              and n not in playing]
    if a.only:
        upload = [u for u in upload if u[1].startswith(tuple(a.only.split(',')))]
        print(f'upload {len(upload)} files ({sum(os.path.getsize(p) for _, _, p in upload) / 1e6:.0f} MB), nothing else')
    delete = [(d, n) for d in files for n in sorted(have[d]) if n not in files[d]]
    lists_have = fpp.get('playlists')
    lists_new = {name for name, _, _ in lists + night_lists}
    drop_lists = [p for p in lists_have if p not in lists_new]
    old_sched = fpp.get('schedule')
    if new_sched is None:            # no show times: keep the entries that still point at something
        seq_names = set(files['sequences'])
        new_sched = [e for e in old_sched
                     if (e['playlist'] in seq_names if e.get('sequence') else e['playlist'] in lists_new)]
    sched_changed = new_sched != old_sched

    if a.only:
        delete, drop_lists, lists, night_lists, sched_changed = [], [], [], [], False
    mb = sum(os.path.getsize(p) for _, _, p in upload) / 1e6
    print(f'upload {len(upload)} files ({mb:.0f} MB); delete {len(delete)} files; write {len(lists) + len(night_lists)} playlists; '
          f'delete {len(drop_lists)} playlists; schedule {len(old_sched)} -> {len(new_sched)} entries'
          + ('' if sched_changed else ' (unchanged)'))
    for d, n, _ in upload:
        print(f'  + {d}/{n}')
    for d, n in delete:
        print(f'  - {d}/{n}' + ('  (playing now: left for the next sync)' if n in playing else ''))
    for name, _, items in lists + night_lists:
        print(f'  = playlist {name} ({len(items)} items)' + ('' if name in lists_have else ', new'))
    for p in drop_lists:
        print(f'  - playlist {p}')
    if sched_changed:
        for e in new_sched:
            print(f"  @ {e['startDate']} {e['startTime'][:5]}-{e['endTime'][:5]} {e['playlist']}")
    if not a.apply:
        print('(plan only: run with --apply)')
        return

    def record():                       # what's on the player now, for the next sync to compare against
        keep = {k: v for k, v in sums.items() if k.split('/', 1)[1] in have.get(k.split('/', 1)[0], {})}
        fpp.call('POST', f'file/uploads/{MANIFEST}', json.dumps(keep, indent=0, sort_keys=True).encode(),
                 'application/octet-stream')

    def on_now():                       # a show may be running, and it moves on while this uploads
        st = fpp.get('fppd/status')
        return {st.get('current_sequence', ''), st.get('current_song', '')}

    for i, (d, n, p) in enumerate(upload, 1):
        if n in on_now():
            print(f'  [{i}/{len(upload)}] {d}/{n} is playing now: left for the next sync')
            continue
        with open(p, 'rb') as f:
            r = fpp.call('POST', f'file/{d}/{q(n)}', f.read(), 'application/octet-stream')
        if not (isinstance(r, dict) and r.get('status') == 'OK'):
            record()
            sys.exit(f'upload of {d}/{n} failed: {r}')
        sums[f'{d}/{n}'] = local[f'{d}/{n}']
        have[d][n] = os.path.getsize(p)
        print(f'  [{i}/{len(upload)}] {d}/{n}')
    for d, n in delete:
        if n not in playing:
            have[d].pop(n, None)
    record()
    for name, desc, items in lists + night_lists:
        old = fpp.get(f'playlist/{q(name)}') if name in lists_have else None
        pl = dict(name=name, version=3, repeat=0, loopCount=0, desc=desc, random=0, empty=False, leadIn=[],
                  mainPlaylist=items if (name, desc, items) in night_lists else keep_order(items, old), leadOut=[])
        fpp.call('POST', f'playlist/{q(name)}', pl)
    if sched_changed:
        fpp.call('POST', 'schedule', new_sched)
        fpp.call('POST', 'schedule/reload', b'')
    for p in drop_lists:
        fpp.call('DELETE', f'playlist/{q(p)}')
    for d, n in delete:
        if n not in playing:
            fpp.call('DELETE', f'file/{d}/{q(n)}')
    print('done')


if __name__ == '__main__':
    main()
