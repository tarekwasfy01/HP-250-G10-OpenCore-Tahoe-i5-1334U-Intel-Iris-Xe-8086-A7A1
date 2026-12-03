#!/usr/bin/env python3
"""Build a private full .pkg from a verified local graphics stack. No downloads."""
from pathlib import Path
import argparse, importlib.util, json, os, shutil, subprocess, tarfile, tempfile

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source-root',type=Path,default=Path('/'))
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();root=Path(__file__).resolve().parent
    spec=importlib.util.spec_from_file_location('stack',root/'stack_runtime.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    manifest={}
    for n in m.TARGETS:
        source=args.source_root/n
        assert source.is_dir(), 'Required local component is missing: '+str(source)
        tree=m.inventory(source)
        assert tree is not None, 'Required local component is empty: '+str(source)
        for rel,digest in tree.items():manifest[(Path(n)/rel).as_posix()]=digest
        subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(source)],check=True)
    assert not args.output.exists(), 'Output exists; choose a new filename'
    with tempfile.TemporaryDirectory(prefix='hp250-pkg-') as temporary:
        work=Path(temporary);scripts=work/'scripts';scripts.mkdir();data=work/'data';payload=data/'payload'
        for n in m.TARGETS:m.copy_checked(args.source_root/n,payload/n)
        (data/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
        for name in ['modules.json','stack_runtime.py']:shutil.copyfile(root/name,data/name)
        shutil.copytree(root/'Licenses',data/'Licenses')
        with tarfile.open(scripts/'payload.tar.gz','w:gz') as archive:archive.add(data,arcname='stack')
        shutil.copyfile(root/'preinstall',scripts/'preinstall');shutil.copyfile(root/'postinstall',scripts/'postinstall')
        for n in ['preinstall','postinstall']:(scripts/n).chmod(0o755)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['/usr/bin/pkgbuild','--nopayload','--scripts',str(scripts),'--identifier','local.hp250.nootedgreen.systemstack','--version','2026.12.03','--install-location','/',str(args.output.resolve())],check=True)
    print('Private full graphics package:',args.output.resolve())
    print('Not Developer ID signed. Requires Python 3 and a matching NootedGreen EFI. No OS build-number gate; payload hashes and code signatures are checked. No EFI is installed.')

if __name__=='__main__':main()
