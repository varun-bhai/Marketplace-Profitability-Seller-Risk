"""Build the GitHub upload folder and matching ZIP without runtime caches."""
from __future__ import annotations
import hashlib,json,shutil,tempfile,zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DIRS=('src','config','docs','tests','sql','notebooks','assets','.github','scripts')
FILES=('README.md','PROJECT_WALKTHROUGH.md','DATA_SOURCES.md','THIRD_PARTY_NOTICES.md','LICENSE','VERIFICATION.md',
       'requirements.txt','requirements-dev.txt','requirements-lock.txt','requirements-notebook.txt','pyproject.toml',
       'run_project.py','Makefile','Dockerfile','.gitignore','.gitattributes','Open Dashboard.command')


def package_project(root:Path=ROOT):
    (root/'.work').mkdir(exist_ok=True)
    if json.loads((root/'reports/local_verification.json').read_text())['status']!='passed':
        raise ValueError('Run the project verification before packaging.')
    test=json.loads((root/'reports/test_summary.json').read_text())
    if test['failures'] or test['errors']:raise ValueError('Tests must pass before packaging.')
    with tempfile.TemporaryDirectory(prefix='package-',dir=root/'.work') as temporary:
        stage=Path(temporary)/'package';stage.mkdir()
        for directory in DIRS:
            shutil.copytree(root/directory,stage/directory,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','.ipynb_checkpoints','.DS_Store'))
        for name in FILES:shutil.copy2(root/name,stage/name)
        shutil.copytree(root/'data/raw',stage/'data/raw')
        shutil.copy2(root/'data/source_manifest.json',stage/'data/source_manifest.json')
        (stage/'data/processed').mkdir()
        excluded=[]
        for path in sorted((root/'data/processed').glob('*.csv')):
            if path.stat().st_size>2*1024*1024:
                excluded.append({'path':path.relative_to(root).as_posix(),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
            else:shutil.copy2(path,stage/'data/processed'/path.name)
        (stage/'data/processed/REBUILD.md').write_text('# Derived analytical tables\n\nRun `python run_project.py` from the repository root before running tests. The command rebuilds these large derived tables from the included raw sources:\n\n'+'\n'.join('- `'+item['path']+'`' for item in excluded)+'\n\nThe local DuckDB database is also rebuilt and is excluded from Git.\n')
        (stage/'data/derived_manifest.json').write_text(json.dumps({'rebuild_command':'python run_project.py','omitted_large_tables':excluded},indent=2)+'\n')
        for directory in ('dashboard','graphs','reports','sql'):
            shutil.copytree(root/'outputs'/directory,stage/'outputs'/directory)
        (stage/'reports').mkdir()
        for path in (root/'reports').glob('*'):
            if path.is_file() and path.suffix in {'.json','.csv','.md','.png'} and path.name!='coverage.json':
                shutil.copy2(path,stage/'reports'/path.name)
        (stage/'references').mkdir()
        shutil.copy2(root/'references/upstream_manifest.json',stage/'references/upstream_manifest.json')
        records=[{'path':p.relative_to(stage).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
                 for p in sorted(stage.rglob('*')) if p.is_file()]
        if any(item['bytes']>=25_000_000 for item in records):raise ValueError('A package file exceeds the chosen web-upload size limit.')
        (stage/'PACKAGE_MANIFEST.json').write_text(json.dumps({'project':'Marketplace Profitability & Seller Risk Analysis',
            'file_count':len(records),'files':records,'rebuild_large_tables_before_tests':True,'code_licence':'MIT'},indent=2)+'\n')
        dest=root/'github_upload'
        if dest.exists():
            backup=root/'.work/previous_github_upload'
            if backup.exists():shutil.rmtree(backup)
            dest.replace(backup)
        shutil.copytree(stage,dest)
    (root/'dist').mkdir(exist_ok=True);output=root/'dist/marketplace-profitability-analysis.zip'
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for path in sorted(dest.rglob('*')):
            if path.is_file():archive.write(path,path.relative_to(dest))
    result={'files_including_manifest':len(records)+1,'zip_bytes':output.stat().st_size,
            'maximum_file_bytes':max(item['bytes'] for item in records),'omitted_rebuildable_tables':len(excluded)}
    print(json.dumps(result,indent=2));return result


if __name__=='__main__':package_project()
