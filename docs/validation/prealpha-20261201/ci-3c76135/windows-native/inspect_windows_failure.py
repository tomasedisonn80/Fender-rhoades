#!/usr/bin/env python3
"""Read-only failure evidence audit, then create-only complete raw retention.

No module, build, CTest or archived command is executed. The retained Windows
job failed; this script verifies that observation and does not turn it into a pass.
"""
import hashlib
import io
import json
from pathlib import Path
import stat
import subprocess
import tarfile
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
INPUT = ROOT / 'build/prealpha-ci-3c76135/windows-native'
REV = '3c7613540a67f7b569b5331179dd533a8e332d9d'

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()

def write_once(path, raw):
    with path.open('xb') as f:
        f.write(raw)

mapping = json.loads((OUT/'artifact-mapping.json').read_bytes())
artifact = mapping['artifacts'][0]
raw = (INPUT/'vst3-diagnostics-Windows-X64.zip').read_bytes()
assert len(raw) == artifact['size_in_bytes'] == 6114742
assert digest(raw) == artifact['digest'].removeprefix('sha256:')
assert artifact['workflow_run']['head_sha'] == REV
z = zipfile.ZipFile(io.BytesIO(raw))
assert z.testzip() is None
infos = z.infolist()
assert len(infos) == 996
assert len({i.filename.casefold() for i in infos}) == len(infos)
for info in infos:
    name = info.filename
    assert name and not name.startswith('/') and '\\' not in name and ':' not in name
    assert all(part not in ('', '.', '..') for part in name.split('/'))
    assert not info.is_dir() and not info.flag_bits & 1
    assert stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG)

before_raw = z.read('ci-evidence/metadata-before.json')
before = json.loads(before_raw)
after = json.loads(z.read('ci-evidence/metadata-after.json'))
assert before['valid'] and after['valid'] and not before['errors'] and not after['errors']
assert after['before_snapshot_sha256'] == digest(before_raw)
assert before['source'] == after['source']
assert before['sdk'] == after['sdk'] and before['baseline_source'] == after['baseline_source']
assert before['source']['commit'] == before['source']['expected_commit'] == REV
assert before['baseline_source']['commit'] == '6c91dab00855b67a559e92edb79ae49e567be469'
for snapshot in [before['source'], before['baseline_source'], *before['sdk'].values()]:
    assert snapshot['tracked_clean'] and not snapshot['tracked_status']
    assert digest(json.dumps(snapshot['files'],sort_keys=True,separators=(',',':')).encode()) == snapshot['files_sha256']

source = {e['path']: e for e in before['source']['files']}
tree = subprocess.check_output(['git','ls-tree','-r','-z',REV],cwd=ROOT)
objects = {}
for row in tree.split(b'\0'):
    if row:
        metadata,path = row.split(b'\t',1)
        mode,kind,oid = metadata.decode().split()
        objects[path.decode()] = (mode,kind,oid)
assert set(source) == set(objects) and len(source) == 1888
p = subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for name,entry in source.items():
    assert objects[name] == (entry['git_mode'],'blob',entry['git_object'])
    assert entry['kind'] == 'file' and entry['git_stage'] == '0'
    p.stdin.write((entry['git_object']+'\n').encode());p.stdin.flush()
    oid,kind,size = p.stdout.readline().decode().split()
    blob = p.stdout.read(int(size));assert p.stdout.read(1) == b'\n'
    assert oid == entry['git_object'] and kind == 'blob'
    assert len(blob) == entry['bytes'] and digest(blob) == entry['sha256']
p.stdin.close();assert p.wait() == 0

commands = []
for name in z.namelist():
    if name.startswith('ci-evidence/') and name.endswith('.command.json'):
        c = json.loads(z.read(name));log = z.read('ci-evidence/'+c['log'])
        assert c['status'] == 'completed'
        assert len(log) == c['log_bytes'] and digest(log) == c['log_sha256']
        expected = 8 if name == 'ci-evidence/ctest.command.json' else 0
        assert c['returncode'] == c['wrapper_returncode'] == expected
        commands.append({'path':name,'command':c['command'],'returncode':c['returncode'],
                         'log_sha256':c['log_sha256']})
assert len(commands) == 8
comparison = json.loads(z.read('ci-evidence/toolchain-comparison.json'))
assert comparison['valid'] and not comparison['errors']
junit = ET.fromstring(z.read('ci-evidence/ctest-junit.xml'))
cases = junit.findall('testcase')
assert len(cases) == 313 and junit.attrib['tests'] == '313'
assert junit.attrib['failures'] == '1' and junit.attrib['disabled'] == junit.attrib['skipped'] == '0'
assert len({c.attrib['name'] for c in cases}) == 313
failed = [c for c in cases if c.find('failure') is not None]
assert len(failed) == 1 and failed[0].attrib['name'] == 'vst3.windows_photo_window'
assert 'FAIL Windows photo window: direct: pump native resize' in failed[0].findtext('system-out')
assert all(c.find('error') is None and c.find('skipped') is None for c in cases)
assert sum(c.attrib['status'] == 'run' for c in cases) == 312
inventory = json.loads(z.read('ci-evidence/ctest-inventory.json'))
assert [x['name'] for x in inventory['tests']] == [x.attrib['name'] for x in cases]
last_log = z.read('build/vst3/Testing/Temporary/LastTest.log').decode()
assert last_log.count('Result: 47 tests passed, 0 tests failed') == 3
assert 'PASS starter presets: files=18 formats=2 cases=36 rejections=324 callbacks=2520 bit_compared_samples=608256 checks=657095' in last_log
module_cases = [x for x in cases if 'moduleinfo_validator' in x.attrib['name']]
assert len(module_cases) == 3 and all(x.attrib['status'] == 'run' for x in module_cases)
internal_skips = [x for x in last_log.splitlines() if 'SKIP' in x]
assert not internal_skips
assert last_log.count('host_arithmetic_injection=unavailable') == 18
legacy = json.loads(z.read('build/vst3/legacy-comparison/Release/report.json'))
assert legacy['status'] == 'passed' and legacy['observed_current_head'] == REV
assert len(legacy['cases']) == 72 and len(legacy['captures']) == 216
assert legacy['summary']['paired_stereo_frames'] == 608256
assert len(legacy['dense_partition_comparisons']) == 36
terminal = json.loads((OUT/'job-terminal.json').read_bytes())
assert terminal['conclusion'] == 'failure' and terminal['status'] == 'completed'
assert all(x['conclusion'] == 'skipped' for x in terminal['steps'] if x['number'] in (20,21))
assert not mapping['windows_install_artifacts']

payloads = []
for info in infos:
    content = z.read(info.filename)
    payloads.append(('windows/'+info.filename,content,{'zip_external_attr':info.external_attr,
        'zip_create_system':info.create_system,'zip_date_time':list(info.date_time),
        'zip_compress_type':info.compress_type}))
job_log = (INPUT/'job-142946902143.log').read_bytes()
payloads.append(('job-142946902143.log',job_log,{}))
retention = {'schema_version':1,'source_revision':REV,'artifact':artifact,
    'scope':'Complete original diagnostic ZIP payload bytes plus decoded GitHub job log. ZIP container metadata described, not recreated.',
    'entries':[{'path':name,'bytes':len(content),'sha256':digest(content),**meta} for name,content,meta in payloads]}
retention_raw = encoded(retention)
archive = OUT/'windows-native-failure-raw.tar.xz'
with tarfile.open(archive,'x:xz',format=tarfile.PAX_FORMAT) as t:
    for name,content in [('RETENTION.json',retention_raw),*[(n,c) for n,c,_ in payloads]]:
        info=tarfile.TarInfo(name);info.size=len(content);info.mode=0o644
        t.addfile(info,io.BytesIO(content))
with tarfile.open(archive,'r:xz') as t:
    assert len(t.getmembers()) == len(payloads)+1
    assert t.extractfile('RETENTION.json').read() == retention_raw
    for name,content,_ in payloads:
        assert t.extractfile(name).read() == content
summary = {'schema_version':1,'source_revision':REV,'run_id':46732361385,'job_id':142946902143,
    'job_conclusion':'failure','audit_status':'passed evidence-integrity checks; native gate failed',
    'inspection_script_sha256':digest(Path(__file__).read_bytes()),
    'source_files':len(source),'source_inventory_sha256':before['source']['files_sha256'],
    'source_tree':before['source']['tree'],'source_git_objects_and_bytes_rechecked':True,
    'source_before_after_identical_clean':True,'sdk_before_after_identical_clean':True,
    'before_snapshot_sha256':digest(before_raw),'environment':before['environment'],
    'toolchain':after['builds'][1]['toolchain'],'commands':commands,
    'ctest':{'tests':313,'passed':312,'failed':1,'skipped':0,'internal_skips':internal_skips,
             'host_arithmetic_injection_unavailable_cases':18,'failed_case':failed[0].attrib,
             'failed_output':failed[0].findtext('system-out'),'sdk_passes_each':47,'moduleinfo_passes':3},
    'legacy_reported_summary':legacy['summary'],
    'legacy_audit_limit':'Summary/source identity inspected; raw traces retained but not re-compared in this failed-gate review.',
    'windows_install_package':'not produced; package/upload steps skipped after failed CTest',
    'retention':{'archive':archive.name,'bytes':archive.stat().st_size,'sha256':digest(archive.read_bytes()),
                 'payload_files':len(payloads),'payload_bytes':sum(len(c) for _,c,_ in payloads),
                 'archive_members':len(payloads)+1,'all_payloads_reread_equal':True},
    'limitations':['Resize-pump error cause is not discriminated by the boolean diagnostic.',
                   'No12-attachment/three-variant native-window pass; only Direct partial progress observed.',
                   'No current Windows install archive, DAW, listening, photograph-pixel, HiDPI, device-timing or fidelity pass.']}
write_once(OUT/'inspection-result.json',encoded(summary))
print(json.dumps({'ctest':summary['ctest'],'retention':summary['retention']},indent=2))
