"""Build the current web client against the snapshot or regenerate all three scenes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASELINE = json.loads((ROOT / 'expected.json').read_text('utf8'))
GEOMETRY = ['td_build.py', 'site_build.py', 'names.py', 'pack_geometry.py', 'pack-zstd.mjs']
CHECKS = ['check-lossless.mjs', 'td-audit.py', 'site-audit.py', 'history-audit.py',
          'arrival-detail-audit.py', 'courtyard-audit.py', 'walkability-check.py', 'verge-audit.py',
          'exterior-audit.py', 'field-audit.py', 'courts-audit.py', 'walks-audit.py',
          'grounds-audit.py', 'sights-audit.py', 'street-audit.py']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_tools():
    if not __debug__:
        sys.exit('Run Python without -O to keep geometry assertions enabled.')
    node = shutil.which('node')
    if not node:
        sys.exit('Node.js is required. See README.md.')
    platform = subprocess.check_output(
        [node, '-p', "process.platform+'-'+process.arch"], text=True).strip()
    pkg = ROOT / 'node_modules' / '@esbuild' / platform
    native = pkg / ('esbuild.exe' if os.name == 'nt' else 'bin/esbuild')
    custom = os.environ.get('ESBUILD_BINARY_PATH')
    if custom:
        native = Path(custom).resolve()
    if not native.is_file():
        sys.exit(f'Missing {native}. Run npm ci or set ESBUILD_BINARY_PATH.')
    os.environ.update(ESBUILD_BINARY_PATH=str(native), PYTHONDONTWRITEBYTECODE='1',
                      OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', NUMEXPR_NUM_THREADS='1')
    return node


def check_fonts(strict):
    for key, (default, sha) in BASELINE['fonts'].items():
        p = Path(os.environ.get(key, default)).resolve()
        if not p.is_file() or (strict and digest(p) != sha):
            sys.exit(f'Check {key}. Choose your own font or use --web. Reference SHA-256: {sha}')
        os.environ[key] = str(p)


def compare(label, actual, reference):
    diff = [k for k in sorted(set(actual) | set(reference)) if actual.get(k) != reference.get(k)]
    print(f'{label} ({len(actual)} files):', ', '.join(diff) if diff else 'OK')
    return not diff


def verify(out, web):
    site = {p.relative_to(out).as_posix(): digest(p) for p in out.rglob('*') if p.is_file()}
    ok = compare('Website', site, BASELINE['site'])
    if not web:
        derived = {f: digest(ROOT / f) for f in BASELINE['derived']}
        ok &= compare('Generated data', derived, BASELINE['derived'])
        with ZipFile(ROOT / '北航三校区导览-V5离线包.zip') as archive:
            offline = {n: hashlib.sha256(archive.read(n)).hexdigest() for n in archive.namelist()}
        ok &= compare('Offline bundle', offline, BASELINE['offline'])
    if not ok:
        sys.exit('Build differs from the reference release. See README.md for version requirements.')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--web', action='store_true', help='Compile the viewer and map using frozen model data.')
    cli.add_argument('--verify', action='store_true', help='Compare with the unmodified reference release.')
    args = cli.parse_args()
    node = require_tools()
    if not args.web:
        check_fonts(args.verify)
    for name in ('qa/observed', 'build/models'):
        (ROOT / name).mkdir(parents=True, exist_ok=True)

    def run(name, *args):
        cmd = [node] if name.endswith('.mjs') else [sys.executable, '-X', 'utf8']
        print('>>', name, *args, flush=True)
        subprocess.run([*cmd, 'tools/' + name, *args], cwd=ROOT, check=True)

    if not args.web:
        for step in GEOMETRY + CHECKS:
            run(step)
    flags = ['--web'] if args.web else []
    output = 'dist' if args.web else 'site-rebuild'
    run('build-plan.py', *flags)
    run('build-site.py', output, *flags)
    if not args.web:
        run('package.py')
    if args.verify:
        verify(ROOT / output, args.web)
    print('Output:', ROOT / output)


if __name__ == '__main__':
    main()
