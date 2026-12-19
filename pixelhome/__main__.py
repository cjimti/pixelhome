"""pixelhome command line.

  python -m pixelhome list                      every home and sequence
  python -m pixelhome build [--out dist] [match ...]
                                                render sequences, write the site to dist/
  python -m pixelhome preview [--occasion O] [--video] match [...]
                                                timeline + stills PNGs (and MP4) into build/preview/
  uv run --group audio python -m pixelhome music [--occasion O] [--video] match [...]
                                                render each matching show's score() to homes/<home>/audio/ (MP3)
  uv run --group audio python -m pixelhome music --stale [--check] [match ...]
                                                re-render the soundtracks whose score no longer matches its MP3
                                                (--check: list them, exit 1 if any)
  uv run --group audio python -m pixelhome music --stamp match [...]
                                                record the matching scores as matching their MP3s, without rendering
  python -m pixelhome restring [--home H] RUN COUNT
                                                a run re-strung with COUNT pixels: home.json and its channels
  uv run --group audio python -m pixelhome intro [--occasion O] match [...]
                                                read each matching sequence's VOICEOVER line in its occasion's voice,
                                                to homes/<home>/intros/ (MP3 + loudness JSON for the FSEQ)
  python -m pixelhome trees model [--home H]    a picture of the living room trees' model (build/trees/model.png)
  python -m pixelhome trees PATTERN [--level L] [--seconds S] [--loop]
                                                stream a test pattern to the trees' WLED over DDP, live
                                                (trees, sweep, chase, off; level is a PWM multiplier, at most 0.5)
  python -m pixelhome glitterball [model]       the glitter ball's numbers, its picture and its wiring map
                                                (build/glitterball/)
  python -m pixelhome glitterball PATTERN [--level L] [--seconds S] [--loop] [--host H]
                                                stream a test pattern to the ball on the bench's WLED over DDP, live
                                                (all, test, rows, wire, sweep, inside, ember, burst, rainbow, glitter,
                                                white, off, or a pixel's number: the string as far as that one, which
                                                blinks; all plays every pattern in turn, the check for a new ball)

`match` is a substring of a sequence id, code or title (case-insensitive).
"""
import argparse, os, sys
from . import catalog
from .build import build, preview


def main():
    ap = argparse.ArgumentParser(prog='python -m pixelhome', description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list')
    b = sub.add_parser('build')
    b.add_argument('--out', default=os.path.join(catalog.ROOT, 'dist'))
    b.add_argument('match', nargs='*')
    p = sub.add_parser('preview')
    p.add_argument('--out', default=os.path.join(catalog.ROOT, 'build', 'preview'))
    p.add_argument('--occasion', help='only load this playlist folder, or every playlist of this occasion')
    p.add_argument('--video', action='store_true', help='also write an MP4 (needs ffmpeg)')
    p.add_argument('match', nargs='+')
    m = sub.add_parser('music')
    m.add_argument('--occasion', help='only load this playlist folder, or every playlist of this occasion')
    m.add_argument('--video', action='store_true', help='also write the preview MP4 with the music')
    m.add_argument('--stale', action='store_true', help="only the scores whose cues no longer match their MP3's")
    m.add_argument('--check', action='store_true', help='with --stale: list them and exit 1 if any, render nothing')
    m.add_argument('--stamp', action='store_true', help="record the scores' cues as matching their MP3s, no render")
    m.add_argument('match', nargs='*')
    r = sub.add_parser('restring')
    r.add_argument('--home', default='cjimti')
    r.add_argument('run')
    r.add_argument('count', type=int)
    i = sub.add_parser('intro')
    i.add_argument('--occasion', help='only load this playlist folder, or every playlist of this occasion')
    i.add_argument('match', nargs='+')
    t = sub.add_parser('trees')
    t.add_argument('what', help='model, or a test pattern: trees, sweep, chase, off')
    t.add_argument('--home', default='cjimti')
    t.add_argument('--level', type=float, default=0.2,
                   help='PWM multiplier for the live stream (default 0.2; WLED applies none of its own brightness)')
    t.add_argument('--seconds', type=float, help="the pattern's length (each has its own default)")
    t.add_argument('--loop', action='store_true', help='repeat until Ctrl-C')
    t.add_argument('--host', help="the trees' controller (default: trees.json's)")
    g = sub.add_parser('glitterball')
    g.add_argument('what', nargs='?', default='model',
                   help="model, a test pattern (all, test, rows, wire, sweep, inside, ember, burst, rainbow, glitter, white, off) "
                        "or a pixel's number")
    g.add_argument('--home', default='cjimti')
    g.add_argument('--level', type=float, default=0.2, help='PWM multiplier, up to 1 (default 0.2; the house runs at 0.8)')
    g.add_argument('--seconds', type=float, help="the pattern's length (each has its own default)")
    g.add_argument('--loop', action='store_true', help='repeat until Ctrl-C')
    g.add_argument('--host', help="the controller (default: glitter-ball.json's bench)")
    a = ap.parse_args()
    if a.cmd == 'list':
        for h in catalog.homes():
            home = catalog.load_home(h)
            print(f'{h}: {home.name} ({home.N} pixels)')
            for s in catalog.sequences(h):
                print(f'  {s.code:6} {s.occasion:12} {s.kind:8} {s.id:16} {s.title}')
    elif a.cmd == 'build':
        build(os.path.abspath(a.out), a.match)
    elif a.cmd == 'intro':
        from .intro import intro
        intro(a.match, a.occasion)
    elif a.cmd == 'music':
        from .audio import music, stamp, stale
        if a.stamp:
            stamp(a.match, a.occasion)
        elif a.stale:
            return stale(a.match, a.occasion, check=a.check, video=a.video)
        else:
            if not a.match:
                ap.error('music needs a match (or --stale)')
            music(a.match, a.occasion, a.video)
    elif a.cmd == 'trees':
        return trees_cmd(ap, a)
    elif a.cmd == 'glitterball':
        glitterball_cmd(ap, a)
    elif a.cmd == 'restring':
        from .restring import restring
        restring(a.home, a.run, a.count)
    else:
        preview(a.match, a.out, a.occasion, a.video)


LEVEL_MAX = 0.5   # WLED's current limiter is off and its brightness doesn't apply to live data


def trees_cmd(ap, a):
    from .trees import Trees, PATTERNS, still, model_frame
    T = Trees(os.path.join(catalog.HOMES, a.home))
    if a.what == 'model':
        out = os.path.join(catalog.ROOT, 'build', 'trees')
        os.makedirs(out, exist_ok=True)
        path = os.path.join(out, 'model.png')
        still(T, model_frame(T), path, 'each string dim at the bottom, bright at the tip')
        for name, idx in T.seg.items():
            print(f'{name:7} {len(idx):4} pixels  nodes {idx[0]}..{idx[-1]}')
        print(f'{T.N} pixels, {T.channels} channels -> {path}')
        return
    if a.what not in PATTERNS:
        ap.error(f"trees: {a.what!r} is not model or a pattern ({', '.join(PATTERNS)})")
    if not 0 < a.level <= LEVEL_MAX:
        ap.error(f'trees: --level must be above 0 and at most {LEVEL_MAX}')
    from .ddp import play
    kw = {'seconds': a.seconds} if a.seconds else {}
    frames = PATTERNS[a.what](T, **kw)
    host = a.host or T.controller['host']
    print(f'{a.what}: {len(frames) * 0.025:.0f}s to {host} at level {a.level}' + (' (looping, Ctrl-C stops)' if a.loop else ''))
    sent = play(frames, host, a.level, T.controller.get('port', 4048), loop=a.loop)
    print(f'sent {sent} frames')


def glitterball_cmd(ap, a):
    from .glitterball import CHECK, GlitterBall, PATTERNS, amps, model_picture, pattern_to, wiring_picture, report
    B = GlitterBall(os.path.join(catalog.HOMES, a.home))
    if a.what != 'model':
        kw = {'seconds': a.seconds} if a.seconds else {}
        if a.what.isdigit() and 1 <= int(a.what) <= B.N:
            frames = pattern_to(B, int(a.what), **kw)
        elif a.what in PATTERNS:
            frames = PATTERNS[a.what](B, **kw)
        else:
            ap.error(f"glitterball: {a.what!r} is not model, a pattern ({', '.join(PATTERNS)}) or a pixel from 1 to {B.N}")
        if not 0 < a.level <= 1:
            ap.error('glitterball: --level must be above 0 and at most 1')
        from .ddp import play
        bench = B.spec['bench']
        host = a.host or bench['host']
        print(f'{a.what}: {len(frames) * 0.025:.0f}s to {host} at level {a.level}, at most {amps(frames, a.level):.1f} A'
              + (' (looping, Ctrl-C stops)' if a.loop else ''))
        if a.what == 'all':
            print('  ' + ', '.join(f'{name} {a.seconds or s:.0f}s' for name, s in CHECK))
        print(f"sent {play(frames, host, a.level, bench['port'], loop=a.loop)} frames")
        return
    out = os.path.join(catalog.ROOT, 'build', 'glitterball')
    os.makedirs(out, exist_ok=True)
    print('\n'.join(report(B)))
    for name, draw in (('model', model_picture), ('wiring', wiring_picture)):
        path = os.path.join(out, f'{name}.png')
        draw(B, path)
        print(path)


if __name__ == '__main__':
    sys.exit(main())
