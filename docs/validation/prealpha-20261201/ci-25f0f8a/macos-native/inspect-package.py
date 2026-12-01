#!/usr/bin/env python3
"""Read-only final Intel macOS install-archive audit; never executes a native file."""
import hashlib,io,json,plistlib,posixpath,re,stat,struct,sys,tarfile,zipfile
from pathlib import Path,PurePosixPath
import xml.etree.ElementTree as ET
REV="25f0f8a025f1d2e132f3d0d1688381b4f4e3271c"
RUN=46736783856
JOB=142962695108
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
def digest(data):return hashlib.sha256(data).hexdigest()
def load_json(data):return json.loads(data)
def safe(name):
    assert name and not name.startswith("/") and "\\" not in name and ":" not in name
    assert all(x not in ("", ".", "..") for x in name.rstrip("/").split("/"))
def once(path,data):
    with path.open("xb") as target:target.write(data)
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def sdk_json(data):
    text=data.decode();out=[];quoted=escaped=False
    for i,char in enumerate(text):
        if quoted:
            out.append(char)
            if escaped:escaped=False
            elif char=="\\":escaped=True
            elif char=='"':quoted=False
        elif char=='"':quoted=True;out.append(char)
        elif char=="," and text[i+1:].lstrip().startswith(("}","]")):continue
        else:out.append(char)
    return json.loads("".join(out))
def version(n):return f"{n>>16}.{(n>>8)&255}.{n&255}"
def macho(data):
    magic,cpu,subtype,kind,ncmds,sizeofcmds,flags,reserved=struct.unpack_from("<8I",data)
    assert magic==0xfeedfacf and cpu==0x01000007
    result={"magic":"MH_MAGIC_64","cpu_type":cpu,"cpu_subtype":subtype,"architecture":"x86_64","filetype":kind,"filetype_name":{6:"MH_DYLIB",8:"MH_BUNDLE"}.get(kind,str(kind)),"load_commands":ncmds,"dependencies":[],"rpaths":[],"deployment":[],"code_signature_load_command":False}
    offset=32
    for _ in range(ncmds):
        cmd,size=struct.unpack_from("<II",data,offset)
        assert size>=8 and offset+size<=32+sizeofcmds<=len(data)
        if cmd in (0xc,0x80000018,0x8000001f,0x80000023,0x20,0xd):
            name_offset,timestamp,current,compatibility=struct.unpack_from("<4I",data,offset+8)
            assert 24<=name_offset<size
            name=data[offset+name_offset:offset+size].split(b"\0",1)[0].decode()
            result["dependencies"].append({"command":hex(cmd),"name":name,"current_version":version(current),"compatibility_version":version(compatibility)})
        elif cmd==0x8000001c:
            name_offset=struct.unpack_from("<I",data,offset+8)[0]
            assert 12<=name_offset<size
            result["rpaths"].append(data[offset+name_offset:offset+size].split(b"\0",1)[0].decode())
        elif cmd==0x32:
            platform,minos,sdk,ntools=struct.unpack_from("<4I",data,offset+8)
            result["deployment"].append({"command":"LC_BUILD_VERSION","platform":platform,"minimum_version":version(minos),"sdk_version":version(sdk),"tools":ntools})
        elif cmd==0x24:
            minos,sdk=struct.unpack_from("<II",data,offset+8)
            result["deployment"].append({"command":"LC_VERSION_MIN_MACOSX","minimum_version":version(minos),"sdk_version":version(sdk)})
        elif cmd==0x1d:result["code_signature_load_command"]=True
        offset+=size
    assert offset==32+sizeofcmds
    return result

diag_path,install_path,metadata_path=map(Path,sys.argv[1:])
observed=load_json(metadata_path.read_bytes())
artifacts=observed["artifacts"]
for path,prefix in [(diag_path,"vst3-diagnostics-"),(install_path,"experimental-vst3-")]:
    artifact=next(a for a in artifacts if a["name"].startswith(prefix))
    raw=path.read_bytes()
    assert len(raw)==artifact["size_in_bytes"] and "sha256:"+digest(raw)==artifact["digest"]
    assert artifact["workflow_run"]["head_sha"]==REV
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    infos=z.infolist();assert len({x.filename.casefold() for x in infos})==len(infos)
    for x in infos:
        safe(x.filename);assert not x.is_dir() and not x.flag_bits&1 and stat.S_IFMT(x.external_attr>>16) in (0,stat.S_IFREG)
    if prefix=="vst3-diagnostics-":diag=z;diag_artifact=artifact
    else:package_zip=z;install_artifact=artifact
before=load_json(diag.read("ci-evidence/metadata-before.json"))
after=load_json(diag.read("ci-evidence/metadata-after.json"))
assert before["valid"] and after["valid"] and not before["errors"] and not after["errors"]
assert before["source"]==after["source"] and before["source"]["commit"]==REV
source_files={x["path"]:x for x in before["source"]["files"]}
inspection=load_json((HERE/"macos-native-inspection-25f0f8a.json").read_bytes())
assert inspection["source_revision"]==REV and inspection["source_objects_and_bytes_verified"] and inspection["metadata_after_valid"]
assert all(c["returncode"]==0 and c["wrapper_returncode"]==0 for c in inspection["commands"].values())
assert not inspection["ctest"]["failed_cases"] and inspection["ctest"]["attributes"]["failures"]=="0"
assert inspection["ctest"]["sdk_validator_summaries"]==[["47","0"]]*3
names={x["name"] for x in inspection["ctest"]["cases"]}
assert {"vst3.sdk_validator","vst3.filtered_sdk_validator","vst3.quadrature_sdk_validator","vst3.moduleinfo_validator","vst3.filtered_moduleinfo_validator","vst3.quadrature_moduleinfo_validator","vst3.starter_presets","vst3.photo_editor_contract"}<=names
assert all(next(x for x in inspection["ctest"]["cases"] if x["name"]==name)["status"]=="run" for name in names if "moduleinfo_validator" in name or "sdk_validator" in name or name=="vst3.starter_presets")
assert any("build-all" in name and "--target" not in command["command"] for name,command in inspection["commands"].items())
ctest_command=next(c for name,c in inspection["commands"].items() if name.endswith("ctest.command.json"))
assert not set(ctest_command["command"])&{"-R","-E","-L","-LE","--exclude-regex","--tests-regex"}
legacy=load_json(diag.read("build/vst3/legacy-comparison/Release/report.json"))
assert legacy["status"]=="passed" and legacy["observed_current_head"]==REV
assert inspection["legacy"]["pairs_directly_compared"]==inspection["legacy"]["pairs_byte_exact"]==144
assert inspection["legacy"]["dense_partitions_all_exact"] and inspection["legacy"]["raw_files_rehashed"]==649
assert "files=18 formats=2 cases=36 rejections=324 callbacks=2520 bit_compared_samples=608256 checks=657095" in inspection["ctest"]["selected_outputs"]["vst3.starter_presets"]
assert len(package_zip.namelist())==3
tar_name=next(n for n in package_zip.namelist() if n.endswith(".tar.gz"))
manifest_name=tar_name.removesuffix(".tar.gz")+".manifest.json"
tar_bytes=package_zip.read(tar_name);manifest_bytes=package_zip.read(manifest_name)
manifest=load_json(manifest_bytes)
assert package_zip.read(tar_name+".sha256").decode().split()==[digest(tar_bytes),tar_name]
assert manifest["source"]["revision"]==REV and not manifest["source"]["dirty"] and not manifest["source"]["status_porcelain"]
assert manifest["platform"]=="Darwin" and manifest["architecture"]=="x86_64"
assert manifest["presets_included"] and manifest["demos_included"]
payloads={};links={};entries={e["path"]:e for e in manifest["entries"]}
with tarfile.open(fileobj=io.BytesIO(tar_bytes),mode="r:gz") as tar:
    members=tar.getmembers();assert len({m.name.casefold() for m in members})==len(members)
    assert set(entries)|{"MANIFEST.json"}=={m.name for m in members}
    for member in members:
        safe(member.name)
        assert member.isfile() or member.isdir() or member.issym()
        assert member.uid==member.gid==member.mtime==0
        if member.name=="MANIFEST.json":
            assert tar.extractfile(member).read()==manifest_bytes and member.mode==0o644;continue
        e=entries[member.name];assert member.mode==e["mode"]
        assert e["type"]==("file" if member.isfile() else "directory" if member.isdir() else "symlink")
        if member.isfile():
            assert member.size==e["size_bytes"]
            data=tar.extractfile(member).read();assert digest(data)==e["sha256"];payloads[member.name]=data
        elif member.issym():
            assert member.linkname==e["target"] and len(member.linkname.encode())==e["size_bytes"] and digest(member.linkname.encode())==e["sha256"]
            assert not member.linkname.startswith("/") and "\\" not in member.linkname and ":" not in member.linkname
            target=posixpath.normpath(posixpath.join(posixpath.dirname(member.name),member.linkname))
            assert target.startswith(member.name.split("/")[0]+"/") and target in entries
            links[member.name]=target
        else:assert member.size==e["size_bytes"]==0
        parent=PurePosixPath(member.name).parent.as_posix()
        if parent!=".":assert entries[parent]["type"]=="directory"
for path in links:
    visited=set();target=path
    while target in links:
        assert target not in visited;visited.add(target);target=links[target]
for e in manifest["source"]["build_input_files"]:
    source=source_files[e["path"]];assert source["bytes"]==e["size_bytes"] and source["sha256"]==e["sha256"]
current_modules=next(b["modules"] for b in after["bundles"] if b["root"].endswith("/build/vst3/VST3/Release"))
assert len(current_modules)==3
native={}
for module in current_modules:
    data=payloads[module["path"]]
    assert len(data)==module["bytes"] and digest(data)==module["sha256"] and entries[module["path"]]["mode"]&0o111
    native[module["path"]]=macho(data)
for variant,bundle in legacy["modules"]["current"].items():
    for path,e in bundle["files"].items():
        assert len(payloads[path])==e["bytes"] and digest(payloads[path])==e["sha256"]
ids = {
    "RhodesResearch": ("BDDA70F46F9244C1A5639EE371A0B804", "EA801E8B97864ED9B3A0E6572D81CE61"),
    "RhodesResearchFiltered": ("4C0E773A24FC4BE9B804BC71B8B98B33", "0569EDDBD21D4568A9ED52C3D8545B6D"),
    "RhodesResearchQuadrature": ("D73B886A72E04FC892435F1DC5F0B6A9", "A45F23E1B68A4D79AF31472C8E909D52"),
}
resources = {
    "rhodes-suitcase.png": ("source", "plugins/vst3/resources/rhodes-suitcase.png"),
    "rhodes-suitcase.uidesc": ("source", "plugins/vst3/resources/rhodes-suitcase.uidesc"),
    "THIRD_PARTY_NOTICES.md": ("source", "plugins/vst3/THIRD_PARTY_NOTICES.md"),
    "Expat-LICENSE.txt": ("source", "plugins/vst3/resources/Expat-LICENSE.txt"),
    "LICENSE.txt": (".", "LICENSE.txt"),
    "VSTGUI-LICENSE.txt": ("vstgui4", "LICENSE"),
    "RapidJSON-LICENSE.txt": ("vstgui4", "vstgui/thirdparty/rapidjson/license.txt"),
    "miniz-LICENSE.txt": ("vstgui4", "vstgui/thirdparty/miniz/LICENSE"),
}
for variant, expected in ids.items():
    prefix = variant + ".vst3/Contents/Resources/"
    info = sdk_json(payloads[prefix + "moduleinfo.json"])
    assert info["Name"] == variant and tuple(c["CID"] for c in info["Classes"]) == expected
    assert info["Classes"][0]["Sub Categories"] == ["Instrument", "Synth"]
    for name, (origin, path) in resources.items():
        inventory = source_files if origin == "source" else {x["path"]: x for x in before["sdk"][origin]["files"]}
        data = payloads[prefix + name]
        assert digest(data) == inventory[path]["sha256"] and len(data) == inventory[path]["bytes"]

for path, data in payloads.items():
    if path.startswith(("presets/", "demos/")) or path in ("RIGHTS.md", "QUICKSTART.md"):
        source = source_files["docs/PREALPHA.md" if path == "QUICKSTART.md" else path]
        assert digest(data) == source["sha256"] and len(data) == source["bytes"]
bank = load_json(payloads["presets/starter/manifest.json"])
assert bank["preset_count"] == len(bank["presets"]) == 18
assert {"presets/starter/" + p["path"] for p in bank["presets"]} == {p for p in payloads if p.endswith(".vstpreset")}
for preset in bank["presets"]:
    data = payloads["presets/starter/" + preset["path"]]
    assert len(data) == preset["bytes"] and digest(data) == preset["sha256"]
    magic, version, class_id, offset = struct.unpack_from("<4sI32sQ", data)
    assert magic == b"VST3" and version == 1 and class_id.decode() == preset["class_id"]
    assert data[offset:offset+4] == b"List" and struct.unpack_from("<I", data, offset+4)[0] == 2
    assert offset + 48 == len(data)
    chunks = [struct.unpack_from("<4sQQ", data, offset+8+i*20) for i in range(2)]
    assert [x[0] for x in chunks] == [b"Comp", b"Info"]
    assert chunks[0][1] == 48 and chunks[0][1] + chunks[0][2] == chunks[1][1]
    assert chunks[1][1] + chunks[1][2] == offset
    state = data[chunks[0][1]:chunks[0][1]+chunks[0][2]]
    assert state.hex() == preset["state_hex"] and len(state) == preset["state_bytes"]
    assert struct.unpack_from("<4sHH", state) == (b"RHST", preset["state_version"], preset["model"])
    ET.fromstring(data[chunks[1][1]:chunks[1][1]+chunks[1][2]])
assert digest(payloads["demos/prealpha-demo.mid"]) == "bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199"

plists={}
for variant in ids:
    stem=variant+".vst3"
    plist=plistlib.loads(payloads[stem+"/Contents/Info.plist"])
    assert plist["CFBundleExecutable"]==variant and plist["CFBundlePackageType"]=="BNDL" and plist["CFBundleName"]==variant
    assert plist["CFBundleIdentifier"]=={"RhodesResearch":"org.rhodesresearch.experimental","RhodesResearchFiltered":"org.rhodesresearch.filtered","RhodesResearchQuadrature":"org.rhodesresearch.quadrature"}[variant]
    assert stem+"/Contents/MacOS/"+variant in native
    plists[stem]=plist
summary={"schema_version":1,"source_revision":REV,"run_id":RUN,"job_id":JOB,"status":"passed","install_artifact":install_artifact,"diagnostic_artifact":diag_artifact,"archive_name":tar_name,"archive_bytes":len(tar_bytes),"archive_sha256":digest(tar_bytes),"manifest_sha256":digest(manifest_bytes),"archive_members":len(members),"payload_entries":len(entries),"payload_regular_files":len(payloads),"payload_directories":sum(e["type"]=="directory" for e in entries.values()),"payload_symlinks":links,"all_payload_hashes_sizes_modes_verified":True,"all_bundle_files_match_observed_current_ci_modules":True,"build_inputs_match_recorded_source":True,"presets":18,"demo_sha256":digest(payloads["demos/prealpha-demo.mid"]),"plists":plists,"native_load_commands":native,"modules":current_modules,"inspection_script_sha256":digest(Path(__file__).read_bytes()),"scope":"Archive and retained CI evidence inspection only. Observed load-command deployment values are not a minimum-OS guarantee; no local native execution, ARM/universal support, attached macOS window, signing/notarization, DAW, listening, audio-device timing or physical-fidelity qualification."}
once(HERE/"macos-install-25f0f8a.manifest.json",manifest_bytes)
once(HERE/"macos-install-25f0f8a.tar.gz.sha256",package_zip.read(tar_name+".sha256"))
once(HERE/"macos-package-inspection-25f0f8a.json",encoded(summary))
print(json.dumps({key:summary[key] for key in ["status","archive_bytes","archive_sha256","archive_members","payload_entries","presets","native_load_commands","plists"]},indent=2))
