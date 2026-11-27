"""Download the files this check needs, and verify them.

From Zenodo record 24383779 (Raj 2026, v0.7, CC BY 4.0): the test archive, the test
register and the sign readings. From GitHub: the corpus file the deposit was built on
(yajnadevam/lipi at the commit its README pins). Nothing is redistributed here.
"""
import hashlib, os, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
RECORD = 'https://zenodo.org/api/records/24383779/files/{}/content'
FILES = {  # md5 as listed by the Zenodo API
    'tests_archive.zip': '90debf23860f984ad56eb73538f08063',
    'test_register_v0.7.json': 'd5c0a3e2c0b017a96cb90e0f621ce7aa',
    'Indus_Sign_Readings_v0.7.csv': 'acfd514e250ae87c1f8f1dbbed9001d9',
}
LIPI = 'https://github.com/yajnadevam/lipi'
LIPI_COMMIT = 'fc8813a52e183d19c441631dc26c33a4dccbea39'
CORPUS_SHA256 = 'b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4'


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def main():
    os.makedirs(DATA, exist_ok=True)
    for name, md5 in FILES.items():
        path = os.path.join(DATA, name)
        if not (os.path.exists(path) and digest(path, 'md5') == md5):
            print('downloading', name)
            urllib.request.urlretrieve(RECORD.format(name), path)
        if digest(path, 'md5') != md5:
            sys.exit(f'{name}: checksum mismatch')
        print('ok', name)

    lipi = os.path.join(DATA, 'lipi')
    if not os.path.isdir(lipi):
        subprocess.run(['git', 'clone', '-q', LIPI, lipi], check=True)
    subprocess.run(['git', '-C', lipi, 'checkout', '-q', LIPI_COMMIT], check=True)
    corpus = os.path.join(lipi, 'src', 'assets', 'data', 'inscriptions.csv')
    if digest(corpus, 'sha256') != CORPUS_SHA256:
        sys.exit('inscriptions.csv: checksum differs from the one in the deposit README')
    print('ok inscriptions.csv (sha256 matches the deposit)')


if __name__ == '__main__':
    main()
