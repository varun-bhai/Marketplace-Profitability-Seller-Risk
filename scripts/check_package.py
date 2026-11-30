"""Check package hashes, local documentation links and an isolated rebuild."""
from __future__ import annotations
import hashlib,json,re,subprocess,sys,tempfile,xml.etree.ElementTree as ET,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def check_package(root:Path=ROOT):
    with tempfile.TemporaryDirectory(prefix='release-check-',dir=root/'.work') as temporary:
        copy=Path(temporary)
        with zipfile.ZipFile(root/'dist/marketplace-profitability-analysis.zip') as z:
            for name in z.namelist():
                if Path(name).is_absolute() or '..' in Path(name).parts or any(p in {'.venv','.work','github_upload','__pycache__'} for p in Path(name).parts):
                    raise ValueError('Unwanted archive member: '+name)
            z.extractall(copy)
        m=json.loads((copy/'PACKAGE_MANIFEST.json').read_text())
        for item in m['files']:
            if hashlib.sha256((copy/item['path']).read_bytes()).hexdigest()!=item['sha256']:raise ValueError('File hash mismatch: '+item['path'])
        broken=[]
        for doc in copy.rglob('*.md'):
            for target in re.findall(r'(?<!!)\[[^\]]+\]\(([^)]+)\)',doc.read_text()):
                target=target.strip('<>').split('#')[0]
                if not target or re.match(r'[A-Za-z][A-Za-z0-9+.-]*:',target):continue
                if not (doc.parent/target).exists():broken.append({'file':doc.relative_to(copy).as_posix(),'target':target})
        if broken:raise ValueError('Broken package links: '+json.dumps(broken))
        (copy/'.work').mkdir()
        for command in ([sys.executable,'run_project.py'],[sys.executable,'-m','pytest','--junitxml=.work/tests.xml']):
            result=subprocess.run(command,cwd=copy,text=True,capture_output=True)
            if result.returncode:raise RuntimeError('Isolated command failed: '+' '.join(command)+'\n'+result.stdout[-6000:]+result.stderr[-3000:])
        compared=[]
        for directory in ('data/raw','data/processed','outputs/sql'):
            for path in sorted((root/directory).glob('*.csv')):
                rel=path.relative_to(root)
                if hashlib.sha256(path.read_bytes()).digest()!=hashlib.sha256((copy/rel).read_bytes()).digest():
                    raise ValueError('Nonreproducible CSV: '+rel.as_posix())
                compared.append(rel.as_posix())
        suites=list(ET.parse(copy/'.work/tests.xml').getroot().iter('testsuite'))
        counts={k:sum(int(s.attrib.get(k,0)) for s in suites) for k in ('tests','failures','errors','skipped')}
        v=json.loads((copy/'reports/local_verification.json').read_text())
        report={'status':'passed','archive_file_hashes_verified':len(m['files']),'local_markdown_links':'all resolve',
                'matching_csv_outputs':len(compared),'compared_files':compared,'fresh_independent_checks':v['checks_passed'],
                'fresh_tests':counts,'environment':'Isolated extracted source tree using the same tested Python environment.',
                'large_derived_tables':'Recreated from bundled raw CSVs before tests; not required in the uploaded source tree.'}
    (root/'reports/package_validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','matching_csv_outputs','fresh_independent_checks','fresh_tests')},indent=2));return report


if __name__=='__main__':check_package()
