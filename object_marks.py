"""The "object marks" (paper section 11.1, register EX18, OM1, M9): signs said to name
the object they are written on.

First the deposit's own count (REP-7: every row of the corpus file, object type from
the ICIT type code), which this reproduces. Then the same test with each distinct
inscription counted once per object type, the unit the paper uses everywhere else
("we count each distinct text once", section 5.2). Sign 790 is the bangle sign the
register (OM1) reports as passing and then leaves out.
"""
import csv, re
from math import comb
from common import CORPUS

CASES = [  # (signs, ICIT type, reading in the deposit)
    ({'840'}, 'BNGL', 'toṭi "armlet" on bangles'),
    ({'061'}, 'TAB:C', 'cempu "copper" on copper tablets'),
    ({'705', '706'}, 'TAB:C', 'kol "smith" on copper tablets'),
    ({'790'}, 'BNGL', 'cuṭar "light, luster" on bangles (left out)'),
]
BONFERRONI = 0.05 / 2655  # the line the deposit applies (OM1)


def fisher_greater(a, n1, c, n2):
    """One-sided Fisher exact p: a of n1 on the type, c of n2 elsewhere."""
    K, T = a + c, n1 + n2
    return sum(comb(K, x) * comb(T - K, n1 - x) for x in range(a, min(n1, K) + 1)) / comb(T, n1)


def test(units, signs, typ):
    a = sum(1 for t, s in units if t == typ and s & signs)
    n1 = sum(1 for t, s in units if t == typ)
    c = sum(1 for t, s in units if t != typ and s & signs)
    n2 = len(units) - n1
    return a, n1, c, n2, fisher_greater(a, n1, c, n2)


def main():
    rows = list(csv.DictReader(open(CORPUS, encoding='utf-8')))
    # the deposit's unit: every row, signs as a set (REP-7/code/object_marks.py)
    faces = [(r['type'].strip(), set(re.findall(r'\d{3}', r['text']))) for r in rows]
    # one unit per distinct inscription within an object type
    seen = {(r['type'].strip(), tuple(re.findall(r'\d{3}', r['text']))) for r in rows}
    distinct = [(t, set(ss)) for t, ss in seen if ss]

    print(f'Bonferroni line used by the deposit: p < {BONFERRONI:.1e}\n')
    for signs, typ, label in CASES:
        print(f"sign {'/'.join(sorted(signs))}, {label}")
        for name, units in (('every copy', faces), ('each inscription once', distinct)):
            a, n1, c, n2, p = test(units, signs, typ)
            mark = 'passes' if p < BONFERRONI else 'fails'
            print(f'  {name:22} {a:>3} of {n1:<4} vs {c:>4} of {n2:<5}  p = {p:.2g}  ({mark})')
        print()

    # why the copper-tablet counts shrink: the same inscriptions recur on many tablets
    copper = [tuple(re.findall(r'\d{3}', r['text'])) for r in rows if r['type'].strip() == 'TAB:C']
    for signs in ({'061'}, {'705', '706'}):
        hits = [t for t in copper if set(t) & signs]
        print(f"copper tablets with sign {'/'.join(sorted(signs))}: {len(hits)} tablets, {len(set(hits))} distinct inscriptions")
        for t in sorted(set(hits), key=hits.count, reverse=True):
            print(f"  {hits.count(t):>2} x {'-'.join(t[::-1])}")


if __name__ == '__main__':
    main()
