"""Rerun the deposit's Tamil vs Sanskrit contest (register M1, archive folder REP-1)
with its own code, then again with one thing broken at a time.

The contest script comes from tests_archive.zip. Two hooks are inserted, each a no-op
unless the CTL environment variable is set, and the output file name gains the control:
  picperm:K  give each sign the picture words of another sign (random permutation K)
  posshuf    swap signs between seals of the same length, each keeping its position
  reverse    read every seal in the opposite direction
  sealshuf   shuffle the order of the signs inside each seal
Score = held-out fit with real names minus held-out fit with scrambled names, per seed,
exactly as in the paper (section 6) and REP-1/RESULT.md.
"""
import collections, concurrent.futures as cf, glob, json, os, shutil, statistics, subprocess, sys, zipfile
from common import ARCHIVE, CORPUS, WORK

REP = os.path.join(WORK, 'REP-1_tamil_vs_sanskrit')
OUT = os.path.join(WORK, 'language_runs')
SEEDS = range(10)
LANGS = ('tamil', 'sanskrit')
CONTROLS = ['none'] + [f'picperm:{k}' for k in range(1, 6)] + ['posshuf', 'reverse', 'sealshuf']

AFTER_WORDS = "for s in NUMSIGN: pw.pop(s, None)\n"
HOOK_WORDS = """CTL = os.environ.get('CTL', '')
if CTL.startswith('picperm'):
    _k = sorted(pw); _v = [pw[k] for k in _k]; random.Random(int(CTL.split(':')[1]) * 1000 + SEED).shuffle(_v)
    pw = collections.defaultdict(set, dict(zip(_k, _v)))
"""
AFTER_SEALS = "seals = [t for t in corpus if t.count('GAP') <= 1 and len(t) - t.count('GAP') >= 2]\n"
HOOK_SEALS = """if CTL == 'sealshuf':
    _r = random.Random(12345 + SEED); seals = [_r.sample(t, len(t)) for t in seals]
elif CTL == 'posshuf':
    _r = random.Random(23456 + SEED); _by = collections.defaultdict(list)
    for i, t in enumerate(seals): _by[len(t)].append(i)
    _new = [list(t) for t in seals]
    for L, ids in _by.items():
        for p in range(L):
            col = [seals[i][p] for i in ids]; _r.shuffle(col)
            for i, x in zip(ids, col): _new[i][p] = x
    seals = _new
elif CTL == 'reverse':
    seals = [t[::-1] for t in seals]
"""
OUTNAME = ("f'{OUT}/{CFG[\"lang\"]}_{MODE}_{SEED}.json'",
           "f'{OUT}/{CFG[\"lang\"]}_{CTL.replace(\":\", \"-\") or \"none\"}_{MODE}_{SEED}.json'")


def setup():
    if not os.path.isdir(REP):
        with zipfile.ZipFile(ARCHIVE) as z:
            for n in z.namelist():
                if n.startswith('REP-1_tamil_vs_sanskrit/'):
                    z.extract(n, WORK)
    shutil.copy(CORPUS, os.path.join(REP, 'inputs_surviving', 'inscriptions.csv'))
    src = open(os.path.join(REP, 'code', 'contest.py'), encoding='utf-8').read()
    for old, new in ((AFTER_WORDS, AFTER_WORDS + HOOK_WORDS), (AFTER_SEALS, AFTER_SEALS + HOOK_SEALS), OUTNAME):
        if src.count(old) != 1:
            sys.exit('contest.py is not the expected version; hook point not found')
        src = src.replace(old, new)
    open(os.path.join(REP, 'code', 'contest_ctl.py'), 'w', encoding='utf-8').write(src)


def run(job):
    ctl, lang, seed, mode = job
    env = dict(os.environ, CTL='' if ctl == 'none' else ctl)
    subprocess.run([sys.executable, '../code/contest_ctl.py', f'cfg_headline_{lang}.json', str(seed), mode, OUT],
                   cwd=os.path.join(REP, 'inputs'), env=env, check=True, capture_output=True)


def main():
    setup()
    os.makedirs(OUT, exist_ok=True)
    jobs = [(c, l, s, m) for c in CONTROLS for l in LANGS for s in SEEDS for m in ('real', 'null')]
    todo = [j for j in jobs if not os.path.exists(f"{OUT}/{j[1]}_{j[0].replace(':', '-')}_{j[3]}_{j[2]}.json")]
    print(f'{len(jobs)} runs ({len(todo)} to do)...', flush=True)
    with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
        list(ex.map(run, todo))

    R = collections.defaultdict(dict)
    for f in glob.glob(f'{OUT}/*.json'):
        lang, ctl, mode, seed = os.path.basename(f)[:-5].rsplit('_', 3)
        R[(lang, ctl)][(int(seed), mode)] = json.load(open(f))['heldout']

    # the unmodified runs must equal the deposit's own archived outputs
    same = total = 0
    for f in glob.glob(os.path.join(REP, 'outputs', 'headline', '*.json')):
        d = json.load(open(f)); total += 1
        same += R[(d['lang'], 'none')].get((d['seed'], d['mode'])) == d['heldout']
    print(f'baseline: {same} of {total} runs identical to the deposit\'s archived outputs\n')

    print(f"{'language':10}{'control':12}{'real - scrambled':>18}{'sd':>6}{'seeds above 0':>15}")
    for lang in LANGS:
        for ctl in CONTROLS:
            r = R[(lang, ctl.replace(':', '-'))]
            d = [r[(s, 'real')] - r[(s, 'null')] for s in SEEDS]
            print(f"{lang:10}{ctl:12}{statistics.mean(d):>+18.0f}{statistics.stdev(d):>6.0f}{sum(x > 0 for x in d):>12}/10")
        print()


if __name__ == '__main__':
    main()
