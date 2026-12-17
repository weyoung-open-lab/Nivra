"""Build Nivra 1.0 archives using only the two published clients and public docs.

Run at the model-v1.0.0 tag with Python 3.11 or later:
    python3 scripts/package_model_1.py path/to/client-zips new-output-directory
Place the original v1.0.0 macOS and v1.1.0 Windows Studio ZIPs in the input directory.
"""
import argparse
import hashlib
import stat
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
CLIENTS = {
    'macOS-arm64': ('Nivra-1.0.0-macOS-arm64.zip',
                    '7f124d79d945da74538cf00dabfabcba9aea185d05d0517889e8ddeaa159ee76'),
    'Windows-x64-Studio': ('Nivra-1.1.0-Windows-x64-Studio.zip',
                           '34ab3e086e3d4a847e1e64de3888a5d786e10e71b9d9e4f31d61785597e7d0b9'),
}
DOCS = ('Start.html', 'MODEL_CARD.md', 'assets/nivra.png', 'benchmarks/report.html',
        'benchmarks/humaneval-45.csv', 'benchmarks/humaneval-45-review.csv',
        'benchmarks/humaneval-45-extra.csv', 'benchmarks/humaneval-references.csv',
        'benchmarks/humaneval.csv', 'benchmarks/verified-9b.csv', 'benchmarks/repair.csv')


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(archive, name, data, executable=False):
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name or ':' in name:
        raise ValueError(name)
    entry = zipfile.ZipInfo('Nivra/' + name, (2026, 12, 17, 0, 0, 0))
    entry.create_system = 3
    mode = 0o755 if executable else 0o644
    entry.external_attr = (stat.S_IFREG | mode) << 16
    archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)


def build(edition, inputs, out):
    dest = out / f'Nivra-1.0-{edition}.zip'
    with zipfile.ZipFile(dest, 'x') as target:
        if edition == 'Report':
            for name in ('LICENSE', 'NOTICE', 'THIRD_PARTY.md'):
                write(target, name, (ROOT / name).read_bytes())
        else:
            filename, digest = CLIENTS[edition]
            source = inputs / filename
            if sha256(source) != digest:
                raise ValueError(f'Unrecognized original archive: {filename}')
            with zipfile.ZipFile(source) as original:
                for item in original.infolist():
                    if item.is_dir():
                        continue
                    mode = item.external_attr >> 16
                    name = item.filename.removeprefix('Nivra/')
                    if stat.S_ISLNK(mode):
                        raise ValueError(name)
                    if name in DOCS:
                        if name not in ('assets/nivra.png', 'benchmarks/report.html'):
                            raise ValueError(f'Unexpected collision: {name}')
                        continue
                    write(target, name, original.read(item), bool(mode & 0o111))
        for name in DOCS:
            write(target, name, (ROOT / name).read_bytes())
    with zipfile.ZipFile(dest) as archive:
        names = archive.namelist()
        if archive.testzip() or len(names) != len(set(names)):
            raise ValueError(f'Archive integrity error: {dest}')
    return dest


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('inputs', type=Path)
    cli.add_argument('out', type=Path)
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    packages = [build(label, args.inputs, args.out) for label in (*CLIENTS, 'Report')]
    hashes = ''.join(f'{sha256(p)}  {p.name}\n' for p in packages)
    (args.out / 'SHA256SUMS.txt').write_bytes(hashes.encode('ascii'))
    print(hashes, end='')


if __name__ == '__main__':
    main()
