#!/usr/bin/env python3
"""Inspect source-bound native CI diagnostics and retain exact ZIP payload bytes.

This does not execute a compiler, test, module or DAW. Run with original ZIP and
public artifact metadata JSON paths. Outputs are create-only beside this script.
"""
import hashlib, io, json, re, stat, subprocess, sys, tarfile, zipfile
from pathlib import Path, PurePosixPath
import xml.etree.ElementTree as ET

REV = "3c7613540a67f7b569b5331179dd533a8e332d9d"
RUN = 46732361263
JOB = 142946901653
BASELINE = "6c91dab00855b67a559e92edb79ae49e567be469"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]

def sha(data): return hashlib.sha256(data).hexdigest()
def encode(value): return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def once(path,data):
    with path.open("xb") as out: out.write(data)
def safe(name):
    assert name and not name.startswith("/") and "\\" not in name and ":" not in name
    assert all(p not in ("", ".", "..") for p in name.split("/"))

zip_path, metadata_path = map(Path,sys.argv[1:])
artifact = json.loads(metadata_path.read_text())
raw = zip_path.read_bytes()
assert len(raw)==artifact["size_in_bytes"] and "sha256:"+sha(raw)==artifact["digest"]
assert artifact["workflow_run"]["head_sha"]==REV
z=zipfile.ZipFile(io.BytesIO(raw))
assert z.testzip() is None
infos=z.infolist()
assert len({i.filename for i in infos})==len(infos)
assert len({i.filename.casefold() for i in infos})==len(infos)
for i in infos:
    safe(i.filename)
    assert not i.flag_bits&1 and not i.is_dir()
    assert stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG)

before_bytes=z.read("ci-evidence/metadata-before.json")
before=json.loads(before_bytes)
after=json.loads(z.read("ci-evidence/metadata-after.json"))
assert before["valid"] and not before["errors"]
assert after["before_snapshot_sha256"]==sha(before_bytes)
assert before["source"]==after["source"]
assert before["sdk"]==after["sdk"]
assert before["baseline_source"]==after["baseline_source"]
assert before["source"]["commit"]==before["source"]["expected_commit"]==REV
assert before["baseline_source"]["commit"]==BASELINE
for snapshot in [before["source"],before["baseline_source"],*before["sdk"].values()]:
    assert snapshot["tracked_clean"] and not snapshot["tracked_status"]
    assert sha(json.dumps(snapshot["files"],sort_keys=True,separators=(",",":")).encode())==snapshot["files_sha256"]
files={e["path"]:e for e in before["source"]["files"]}
tree={}
for row in subprocess.check_output(["git","ls-tree","-r","-z",REV],cwd=ROOT).split(b"\0"):
    if row:
        meta,path=row.split(b"\t",1)
        tree[path.decode()]=tuple(meta.decode().split())
assert set(files)==set(tree)
p=subprocess.Popen(["git","cat-file","--batch"],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for path,e in files.items():
    assert e["kind"]=="file" and e["git_stage"]=="0"
    assert tree[path]==(e["git_mode"],"blob",e["git_object"])
    p.stdin.write((e["git_object"]+"\n").encode());p.stdin.flush()
    oid,kind,size=p.stdout.readline().decode().split()
    data=p.stdout.read(int(size));assert p.stdout.read(1)==b"\n" and kind=="blob"
    assert len(data)==e["bytes"] and sha(data)==e["sha256"]
p.stdin.close();assert p.wait()==0
commands={}
for name in z.namelist():
    if name.startswith("ci-evidence/") and name.endswith(".command.json"):
        c=json.loads(z.read(name));log=z.read("ci-evidence/"+c["log"])
        assert len(log)==c["log_bytes"] and sha(log)==c["log_sha256"]
        commands[name]=c
summary={"schema_version":1,"source_revision":REV,"run_id":RUN,"job_id":JOB,
         "source_inventory_sha256":before["source"]["files_sha256"],"source_files":len(files),
         "source_tree":before["source"]["tree"],"source_objects_and_bytes_verified":True,
         "source_sdk_baseline_before_after_clean_identical":True,
         "metadata_after_valid":after["valid"],"metadata_after_errors":after["errors"],
         "environment":before["environment"],"builds":after["builds"],
         "commands":commands,"ctest":None,"legacy":None}
if "ci-evidence/toolchain-comparison.json" in z.namelist():
    summary["toolchain_comparison"]=json.loads(z.read("ci-evidence/toolchain-comparison.json"))
if "ci-evidence/ctest-junit.xml" in z.namelist():
    suite=ET.fromstring(z.read("ci-evidence/ctest-junit.xml"));cases=suite.findall("testcase")
    assert len(cases)==int(suite.attrib["tests"]) and len({c.attrib["name"] for c in cases})==len(cases)
    ctest={"attributes":suite.attrib,"cases":[{"name":c.attrib["name"],"status":c.attrib["status"],
          "failure":c.find("failure") is not None,"error":c.find("error") is not None,
          "skipped":c.find("skipped") is not None} for c in cases]}
    full=z.read("build/vst3/Testing/Temporary/LastTest.log").decode()
    ctest["sdk_validator_summaries"]=re.findall(r"Result: (\d+) tests passed, (\d+) tests failed",full)
    ctest["internal_skip_lines"]=[line for line in full.splitlines() if "SKIP" in line]
    summary["ctest"]=ctest
legacy_prefix="build/vst3/legacy-comparison/Release/"
if legacy_prefix+"report.json" in z.namelist():
    data=z.read(legacy_prefix+"report.json");legacy=json.loads(data)
    prefix=legacy_prefix+legacy["raw_directory"]+"/"
    assert z.read(prefix+"report.json")==data
    manifest_bytes=z.read(prefix+"manifest.json");manifest=json.loads(manifest_bytes)
    assert sha(manifest_bytes)==legacy["raw_manifest_sha256"]
    assert len(manifest["files"])==legacy["raw_manifest_file_count"]
    for path,e in manifest["files"].items():
        b=z.read(prefix+path);assert len(b)==e["bytes"] and sha(b)==e["sha256"]
    assert legacy["observed_current_head"]==REV and legacy["baseline_revision"]==BASELINE
    assert all(files[path]["sha256"]==value for path,value in legacy["source_fingerprints"].items())
    captures={c["capture_id"]:c for c in legacy["captures"]};pairs=0;exact=0
    for case in legacy["cases"]:
        for compare in case["comparisons"]:
            a=captures[compare["baseline_capture_id"]];b=captures[compare["current_capture_id"]]
            same=z.read(prefix+a["trace_path"])==z.read(prefix+b["trace_path"])
            assert compare["sample_bytes_exact"]==same
            pairs+=1;exact+=same
    summary["legacy"]={"status":legacy["status"],"summary":legacy["summary"],
                        "fixtures":len(legacy["cases"]),"captures":len(captures),
                        "raw_files_rehashed":len(manifest["files"]),
                        "pairs_directly_compared":pairs,"pairs_byte_exact":exact,
                        "raw_manifest_sha256":sha(manifest_bytes)}
entries=[]
for info in infos:
    b=z.read(info.filename)
    entries.append({"path":info.filename,"bytes":len(b),"sha256":sha(b),
        "zip_external_attr":info.external_attr,"zip_create_system":info.create_system,
        "zip_date_time":list(info.date_time),"zip_compress_type":info.compress_type})
retention={"schema_version":1,"source_revision":REV,"run_id":RUN,"job_id":JOB,
           "artifact":artifact,"entries":entries,
           "scope":"Exact ZIP regular-file payloads retained under macos/; original ZIP container metadata described, not recreated."}
retained_bytes=encode(retention)
archive=HERE/"macos-diagnostics-full-3c76135.tar.xz"
with tarfile.open(archive,"x:xz",format=tarfile.PAX_FORMAT) as target:
    for name,b in [("RETENTION.json",retained_bytes),*[("macos/"+e["path"],z.read(e["path"])) for e in entries]]:
        member=tarfile.TarInfo(name);member.size=len(b);member.mode=0o644
        target.addfile(member,io.BytesIO(b))
with tarfile.open(archive,"r:xz") as retained:
    assert len(retained.getmembers())==len(entries)+1
    assert retained.extractfile("RETENTION.json").read()==retained_bytes
    for e in entries: assert retained.extractfile("macos/"+e["path"]).read()==z.read(e["path"])
summary["retention"]={"archive":archive.name,"bytes":archive.stat().st_size,
   "sha256":sha(archive.read_bytes()),"payload_files":len(entries),
   "payload_bytes":sum(e["bytes"] for e in entries),"all_payloads_reread_equal":True}
summary["inspector_sha256"]=sha(Path(__file__).read_bytes())
summary["scope"]="Actual CI evidence inspection only; no local native execution, DAW, attached macOS window, listening, audio-device, minimum-OS or physical-fidelity validation."
once(HERE/"macos-native-inspection-3c76135.json",encode(summary))
print(json.dumps({"source_files":len(files),"after_valid":after["valid"],
      "ctest":summary["ctest"]["attributes"] if summary["ctest"] else None,
      "legacy":summary["legacy"],"retention":summary["retention"]},indent=2))
