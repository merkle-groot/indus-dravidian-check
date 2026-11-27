import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
WORK = os.path.join(HERE, 'work')
CORPUS = os.path.join(DATA, 'lipi', 'src', 'assets', 'data', 'inscriptions.csv')
ARCHIVE = os.path.join(DATA, 'tests_archive.zip')
REGISTER = os.path.join(DATA, 'test_register_v0.7.json')
READINGS = os.path.join(DATA, 'Indus_Sign_Readings_v0.7.csv')

for _p in (CORPUS, ARCHIVE, REGISTER, READINGS):
    if not os.path.exists(_p):
        raise SystemExit(f'missing {_p}: run python3 fetch.py first')
