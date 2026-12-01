"""Inspect retained final Foundation artifacts; no product commands are executed."""
from pathlib import Path, PurePosixPath
from collections import Counter
import hashlib, io, json, re, stat, subprocess, tarfile, zipfile
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
REV='25f0f8a025f1d2e132f3d0d1688381b4f4e3271c'
RUN=46736783761
INPUT=ROOT/'build/prealpha-ci-25f0f8a/foundation'
def sha(b): return hashlib.sha256(b).hexdigest()
def encoded(v): return (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def write_once(p,b):
    with p.open('xb') as f: f.write(b)
obs=json.loads((HERE/'observed.json').read_bytes())
assert obs['source_commit']==REV and obs['run_id']==RUN
assert len(obs['jobs'])==5 and all(j['conclusion']=='success' for j in obs['jobs'])
report={'schema_version':1,'source_commit':REV,'run_id':RUN,'scope':'Five completed Linux/Windows Foundation jobs; macOS queued jobs are not included.','jobs':{}}
payloads={}; inventory=[]; sources=[]
for art in obs['artifacts']:
    name=art['name'].split('-'+REV)[0]
    raw=(INPUT/(name+'.zip')).read_bytes()
    assert len(raw)==art['size_in_bytes'] and 'sha256:'+sha(raw)==art['digest']
    assert art['workflow_run']['head_sha']==REV and art['workflow_run']['id']==RUN
    z=zipfile.ZipFile(io.BytesIO(raw)); assert z.testzip() is None
    assert len(z.namelist())==len(set(z.namelist()))
    data={}
    for item in z.infolist():
        p=PurePosixPath(item.filename)
        assert not p.is_absolute() and '..' not in p.parts and '\\' not in item.filename and ':' not in item.filename
        assert not item.is_dir() and stat.S_IFMT(item.external_attr>>16) in (0,stat.S_IFREG)
        b=z.read(item); data[item.filename]=b; key=name+'/'+item.filename
        assert key not in payloads; payloads[key]=b
        inventory.append({'path':key,'bytes':len(b),'sha256':sha(b),'artifact_id':art['id'],'zip_crc32':item.CRC})
    prefix='' if 'contracts' in name else 'ci-evidence/'
    before_raw=data[prefix+'metadata-before.json']
    before=json.loads(before_raw); after=json.loads(data[prefix+'metadata-after.json'])
    assert before['valid'] and after['valid'] and not before['errors'] and not after['errors']
    assert after['before_snapshot_sha256']==sha(before_raw)
    assert before['source']==after['source']
    s=before['source']; assert s['commit']==s['expected_commit']==REV and s['tracked_clean'] and not s['tracked_status']
    assert sha(json.dumps(s['files'],sort_keys=True,separators=(',',':')).encode())==s['files_sha256']
    sources.append(s)
    env=after['environment']; assert env['github']['GITHUB_SHA']==REV and env['github']['CI_JOB_STATUS']=='success'
    commands=[]
    for path,b in data.items():
        if path.endswith('.command.json'):
            c=json.loads(b); assert c['status']=='completed' and c['returncode']==c['wrapper_returncode']==0
            log=data[prefix+c['log']]; assert len(log)==c['log_bytes'] and sha(log)==c['log_sha256']; commands.append(c)
    r={'artifact_id':art['id'],'artifact_zip_sha256':sha(raw),'before_metadata_sha256':sha(before_raw),'after_metadata_sha256':sha(data[prefix+'metadata-after.json']),'source_clean_unchanged':True,'source_files':len(s['files']),'source_files_sha256':s['files_sha256'],'environment':env,'commands':commands}
    if 'contracts' in name:
        log=data['python-tests.log'].decode(); lines=log.splitlines()
        starts=list(re.finditer(r'(?m)^test[^\r\n]*\([^()\r\n]+\) \.\.\. ',log))
        statuses=[]; interleaved=[]
        for index,start in enumerate(starts):
            block=log[start.end():starts[index+1].start() if index+1<len(starts) else len(log)]
            terminal=re.findall(r'(?m)^(ok|skipped\b[^\r\n]*|FAIL|ERROR)\r?$',block)
            assert terminal
            statuses.append(terminal[-1].split(' ',1)[0])
            if 'Traceback (most recent call last)' in block:
                interleaved.append({'test':start.group().strip(),'terminal_status':terminal[-1]})
        counts=Counter(statuses)
        summary=re.search(r'Ran (\d+) tests in ([0-9.]+)s',log); assert summary
        total=int(summary[1]); assert total==sum(counts.values()) and not counts['FAIL'] and not counts['ERROR']
        skipped=[line for line in lines if ' ... skipped ' in line]
        assert len(skipped)==counts['skipped'] and f"OK (skipped={len(skipped)})" in log
        expected=(993,72) if 'Windows' in name else (1014,51)
        assert (counts['ok'],counts['skipped'])==expected and total==1065
        suites={}
        for module in ['test_build_prealpha','test_package_prealpha','test_starter_presets','test_prealpha_demo','test_prealpha_campaign']:
            selected=[line for line in lines if '('+module+'.' in line]
            outcomes=Counter(re.findall(r'\.\.\. (ok|skipped|FAIL|ERROR)','\n'.join(selected)))
            assert selected and not outcomes['FAIL'] and not outcomes['ERROR']
            suites[module]={'total':len(selected),'successful':outcomes['ok'],'skipped':outcomes['skipped']}
        r['python']={'total':total,'successful':counts['ok'],'skipped':counts['skipped'],'failures':0,'errors':0,'seconds':float(summary[2]),'interleaved_traceback_cases':interleaved,'skipped_case_lines':skipped,'selected_suites':suites}
    else:
        junit=ET.fromstring(data[prefix+'ctest-junit.xml']); cases=junit.findall('testcase')
        expected=204 if 'Windows' in name else 207
        assert len(cases)==int(junit.attrib['tests'])==expected
        assert all(junit.attrib[k]=='0' for k in ['failures','disabled','skipped'])
        assert all(c.attrib['status']=='run' and all(c.find(k) is None for k in ['failure','error','skipped']) for c in cases)
        names=[c.attrib['name'] for c in cases]; assert len(names)==len(set(names))
        inv=json.loads(data[prefix+'ctest-inventory.json']); assert set(names)=={t['name'] for t in inv['tests']}
        last=data[next(n for n in data if n.endswith('/LastTest.log'))].decode()
        skips=[line for line in last.splitlines() if 'SKIP' in line]
        assert not re.search(r'AddressSanitizer|UndefinedBehaviorSanitizer|runtime error:',last)
        r['ctest']={'tests':expected,'passed':expected,'failures':0,'ctest_skips':0,'internal_skips':skips,'seconds':float(junit.attrib['time'])}
        r['builds']=after['builds']
    report['jobs'][name]=r
assert all({k:v for k,v in s.items() if k!='root'}=={k:v for k,v in sources[0].items() if k!='root'} for s in sources)
source=sources[0]
entries={}
for row in subprocess.check_output(['git','ls-tree','-r','-z',REV],cwd=ROOT).split(b'\0'):
    if row:
        m,n=row.split(b'\t',1); entries[n.decode()]=tuple(m.decode().split())
files={f['path']:f for f in source['files']}; assert set(files)==set(entries)
proc=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for path,f in files.items():
    assert f['kind']=='file' and f['git_stage']=='0' and entries[path]==(f['git_mode'],'blob',f['git_object'])
    proc.stdin.write((f['git_object']+'\n').encode()); proc.stdin.flush()
    header=proc.stdout.readline().decode().split(); assert header[:2]==[f['git_object'],'blob']
    raw=proc.stdout.read(int(header[2])); assert proc.stdout.read(1)==b'\n'
    assert len(raw)==f['bytes'] and sha(raw)==f['sha256']
proc.stdin.close(); assert proc.wait()==0
report['source_inventory']={'files':len(files),'sha256':source['files_sha256'],'all_git_objects_modes_sizes_bytes_verified':True,'all_five_source_inventories_equal':True,'platform_checkout_roots':sorted({s['root'] for s in sources})}
retention={'schema_version':1,'scope':'Exact decoded payload bytes from five original Foundation artifact ZIPs; original ZIP containers not reconstructed.','source_commit':REV,'run_id':RUN,'artifacts':obs['artifacts'],'files':inventory}
archive=HERE/'foundation-diagnostics-full.tar.xz'
with tarfile.open(archive,'x:xz') as t:
    for name,b in sorted(payloads.items()):
        info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;info.mtime=0;t.addfile(info,io.BytesIO(b))
    b=encoded(retention);info=tarfile.TarInfo('RETENTION.json');info.size=len(b);info.mode=0o644;t.addfile(info,io.BytesIO(b))
with tarfile.open(archive) as t:
    assert len(t.getmembers())==len(payloads)+1
    for name,b in payloads.items(): assert t.extractfile(name).read()==b
report['retention']={'archive':archive.name,'bytes':archive.stat().st_size,'sha256':sha(archive.read_bytes()),'payload_files':len(payloads),'payload_bytes':sum(map(len,payloads.values())),'all_payloads_reread_equal':True}
report['limitations']=['Not a whole-workflow green result: current ARM macOS jobs were queued at observation.','Internal CTest subcheck skips and optional/platform Python skips remain explicit. The Windows intentionally undecodable-worker test logs a reader-thread UnicodeDecodeError and then reports ok; raw output and its case identity are retained.','No product command, DAW, audio-device, listening or physical measurement was executed by this inspection.']
write_once(HERE/'inspection-result.json',encoded(report))
print(json.dumps({'source_inventory':report['source_inventory'],'jobs':{k:{'ctest':v.get('ctest'),'python':{a:b for a,b in v.get('python',{}).items() if a not in ['skipped_case_lines','selected_suites']}} for k,v in report['jobs'].items()},'retention':report['retention']},indent=2))
