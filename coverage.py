"""How much of the writing the 150 read signs cover, against the 150 commonest signs.

The deposit's headline: the readings "account for 86% of all legible sign uses", and
63% of complete faces (51% of distinct complete texts) have a reading for every sign.
Any 150 values given to the 150 commonest signs would score that much or more.
"""
import collections, csv, re
from common import CORPUS, READINGS


def main():
    read = {r['sign'].zfill(3) for r in csv.DictReader(open(READINGS, encoding='utf-8-sig'))}
    faces = []
    for r in csv.DictReader(open(CORPUS, encoding='utf-8')):
        t = r['text'].strip()
        ss = [s for s in re.findall(r'\d{3}', t) if s != '999']
        if ss:  # complete as in the deposit: no damage marks, no sign 000, one line
            faces.append((ss, not ('[' in t or ']' in t or '/' in t or '000' in ss)))

    uses = collections.Counter(s for ss, _ in faces for s in ss if s != '000')
    total = sum(uses.values())
    common = {s for s, _ in uses.most_common(len(read))}
    complete = [ss for ss, ok in faces if ok]
    texts = {tuple(ss) for ss in complete}

    def row(label, signs):
        cover = sum(uses[s] for s in signs) / total
        full_faces = sum(all(s in signs for s in ss) for ss in complete) / len(complete)
        full_texts = sum(all(s in signs for s in t) for t in texts) / len(texts)
        print(f'{label:34}{cover:>12.1%}{full_faces:>16.1%}{full_texts:>16.1%}')

    print(f"{'':34}{'sign uses':>12}{'complete faces':>16}{'distinct texts':>16}")
    row(f'their {len(read)} read signs', read)
    row(f'the {len(read)} commonest signs, any values', common)
    print(f'\n({len(complete):,} complete faces, {len(texts):,} distinct complete texts, '
          f'{len(read & common)} of their signs are among the {len(read)} commonest)')


if __name__ == '__main__':
    main()
