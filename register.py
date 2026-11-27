"""Print the entries of the deposit's own test register that the README cites."""
import json, textwrap
from common import REGISTER

CITED = {
    'Findspot tests planned in advance (the thread shows single seals instead)':
        ['G63', 'G64', 'G67', 'G69', 'G81'],
    'How the bangle check started, and the scan that followed':
        ['EX18', 'OM1'],
    'The "copper" sign: picture, name list, meaning test':
        ['E8', 'D64', 'X4b'],
    'Picture pass bands changed after the results; the author\'s judgment as a picture line':
        ['V2-P-C', 'V3-224-S', 'M6'],
}


def main():
    reg = {r['code']: r for r in json.load(open(REGISTER, encoding='utf-8'))}
    for heading, codes in CITED.items():
        print(heading.upper())
        for c in codes:
            r = reg[c]
            print(f"\n  {c} ({r['date']}) {r['name']}")
            print(f"  plan: {r['plan'][:90]}")
            print(f"  outcome: {r['outcome']}")
            for k in ('result', 'what changed'):
                print(textwrap.fill(f'{k}: {r[k]}', 100, initial_indent='  ', subsequent_indent='    '))
        print('\n')


if __name__ == '__main__':
    main()
