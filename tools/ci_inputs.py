"""Cold input validation for a future manual public verification. No network in a rehearsal."""
from __future__ import annotations

import argparse
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

import ci_workflows as workflows
import compare_platforms as cross
from freeze_p1 import require
import package_t1 as pkg
import reference_ci as ref
import run_local as local

ROOT = pkg.ROOT
WORK = ROOT/"out"/"ci"/"work"
FROZEN = ("s9","s10-first","s10-repeat","s12","s13","s14","s15","s16","s17","s18")
WALL = "fb74aeca1d133477c"


def live():
    """The future workflow also guards the repository visibility before any job step."""
    require(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_EVENT_NAME")=="workflow_dispatch"
            and os.environ.get("RUNNER_OS")=="Linux" and os.name=="posix","Only manual Linux verification")
    event = Path(os.environ.get("GITHUB_EVENT_PATH",""))
    require(event.is_file() and event.stat().st_size<1024*1024,"Missing dispatch event")
    notice = cross.read_json(event.read_bytes())
    require(notice["repository"]["private"] is False and notice["repository"]["visibility"]=="public"
            and notice["repository"]["full_name"]==os.environ.get("GITHUB_REPOSITORY"),"Public project only")
    commit = os.environ.get("GITHUB_SHA","")
    require(re.fullmatch("[0-9a-f]{40}",commit) and git("rev-parse","HEAD").decode().strip()==commit,
            "Wrong verification checkout")
    require(re.fullmatch("[1-9][0-9]*",os.environ.get("GITHUB_RUN_ID","")),"Missing run identity")
    return dict(commit=commit,run=os.environ["GITHUB_RUN_ID"])


def git(*args,data=None):
    env=dict(os.environ,GIT_NO_LAZY_FETCH="1",GIT_NO_REPLACE_OBJECTS="1",GIT_ALLOW_PROTOCOL="",GIT_TERMINAL_PROMPT="0")
    return subprocess.check_output(["git","-C",str(ROOT),*args],input=data,env=env,stderr=subprocess.PIPE)


def validate_bytes(payload,spec):
    require(len(payload)==spec["bytes"],"Input length mismatch")
    require(sha256(payload).hexdigest()==spec["sha256"],"Input checksum mismatch")
    return payload


def download(url,spec):
    """Never called by the rehearsal or scanner. Reject the documentation landing page."""
    require("TODO(url)" not in url and url!=workflows.benchmarks()["input"]["sourcePage"],"TODO(url) needs review")
    parsed=urlsplit(url)
    require(parsed.scheme=="https" and parsed.hostname and parsed.path.startswith("/") and
            not parsed.username and not parsed.password and not parsed.fragment and not parsed.query,
            "Reviewed direct HTTPS file required")
    live()
    from urllib.request import HTTPRedirectHandler,build_opener
    class Direct(HTTPRedirectHandler):
        def redirect_request(self,*unused):
            raise ValueError("Use the reviewed direct download, without redirects")
    with build_opener(Direct).open(url,timeout=180) as response:
        require(response.status==200 and response.url==url,"Unexpected data response")
        return validate_bytes(response.read(spec["bytes"]+1),spec)


def fresh(path,data):
    require(path.resolve()==path and ROOT in path.parents,"Redirected or external destination")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:
        require(f.write(data)==len(data),"Truncated output")


def frozen_files(info):
    """Read only verified stage dependencies from a historical tree in this local checkout."""
    spec=info["frozen"]
    tree=spec["tree"]
    require(re.fullmatch("[a-f0-9]{40}",tree),"Frozen tree")
    data=git("show",tree+":stage_versions.json")
    require(sha256(data).hexdigest()==spec["manifest"],"Frozen manifest digest")
    m=cross.read_json(data)
    stage=m["stages"][info["stage"]]
    require(stage["computeVersion"]==info["calculation"] and m["framework"]["version"]==WALL,"Frozen stage identity")
    listed=set(git("ls-tree","-r","--name-only",tree,"--","src/+rap").decode("ascii").splitlines())
    selected=sorted({*stage["files"],*m["framework"]["files"],*listed,"stage_versions.json"})
    require(len(selected)==spec["members"] and all(re.fullmatch(
            r"src/\+rap/[a-zA-Z0-9_]+\.m|START_HERE\.m|stage_versions\.json|config/frozen_p1\.json|"
            r"docs/genai/[a-z_]+\.json|tests/fixtures/[A-Za-z0-9_]+\.json",p) for p in selected),"Frozen source names")
    command="".join(tree+":"+key+"\n" for key in selected).encode("ascii")
    stream=io.BytesIO(git("cat-file","--batch",data=command))
    h=sha256()
    files={}
    for key in selected:
        head=stream.readline().split()
        require(len(head)==3 and head[1]==b"blob" and 0<int(head[2])<=131072,"Missing frozen source")
        raw=stream.read(int(head[2]))
        require(len(raw)==int(head[2]) and stream.read(1)==b"\n","Incomplete source stream")
        h.update(key.encode("ascii")+b"\0"+sha256(raw).digest())
        files[key]=raw
    require(not stream.read(1) and h.hexdigest()==spec["digest"],"Different frozen source")
    require(sha256(files[pkg.FROZEN]).hexdigest()==pkg.FROZEN_SHA,"Frozen P1 plan")
    for block in (m["framework"],stage):
        require(pkg.stage_digest(block["files"],block.get("revision"),reader=files.__getitem__)==block["sha256"],
                "Wrong source computation hash")
    return files


def check_snapshots():
    runs=workflows.benchmarks()["stages"]
    counts={}
    for k in FROZEN:
        files=frozen_files(runs[k])
        counts[k]=len(files)
        require(files["src/+rap/codeVersion.m"].startswith(b"function"),"Missing release labels")
    return counts


def pilot(raw):
    """Recover only the approved 50 rows using the established split and both prior commitments."""
    import reference_pallet as pallet
    source=json.loads(raw)
    answer=local.tuning_reference(source,50)
    ids=[t["orderId"] for t in answer["orders"]]
    require(len(ids)==len(set(ids))==50 and pallet.orders.ids_digest(ids)==pallet.frozen()["orderIdsSha256"],
            "Tuning roster differs from the freeze")
    rows={}
    for rank,key in enumerate(ids,1):
        boxes=source[key]["item_sequence"]
        row=[]
        classes={}
        for i in range(1,len(boxes)+1):
            obj=boxes[str(i)]
            dimensions=pallet.orders.dimensions(obj)
            require(obj["sequence"]==i and all(int(x)==x for x in dimensions),"Unexpected pilot carton")
            row.append((*map(int,dimensions),obj["weight/kg"],classes.setdefault(obj["article"],len(classes)+1)))
        rows[rank]=row
    payload=pallet.manifest(rows)
    require(local.sha(payload)==pallet.TUNING_SHA,"Tuning-only projection differs from the recorded SHA-256")
    return payload


def project_history(folder):
    """Prepare anonymous S17 inputs for private review. Never distribute the source ZIP."""
    import reference_execution as timed
    target=Path(folder).absolute()
    require(target.resolve()==target and ROOT/"out" in target.parents and not target.exists(),"Fresh local history folder")
    entries=workflows.benchmarks()["history"]["cases"]
    saved=timed.saved()
    require(sorted(saved)==sorted(entries),"E7 selection")
    for key,spec in entries.items():
        raw=validate_bytes(timed.encoded(saved[key]),spec)
        fresh(target/(key+".json"),raw)
    print("Prepared three projected simulation logs for local review only.")


def configuration(ident,part):
    runs=workflows.benchmarks()["stages"]
    require(ident in runs and ident!="s1","Unsupported job")
    data=runs[ident]
    count=data["parts"]
    require(type(part) is int and (1<=part<=count or (part==0 and count>1)),"Unexpected worker number")
    stage=data["stage"]
    groups,final=ref.jobs(stage,count)
    full=ref.names(stage)
    ref.check_order(full,groups,final)
    if "frozen" in data:
        release=data["source"]
        version=data["calculation"]
    else:
        release=pkg.RELEASE
        version=pkg.load_manifest()["stages"][stage]["computeVersion"]
        require(version==data["calculation"],"Review the changed computation before verification")
    return dict(key=ident,stage=stage,part=part,parts=count,codeVersion=release,computeVersion=version,
                frameworkVersion=WALL,all=full,selected=groups[part-1] if part else full,
                groups=groups,terminal=final,hasVerdict=stage in ("S9","S10"))


def prepare_reference(key,path,code):
    """Construct oracle files before MATLAB. Results cannot choose the verification inputs."""
    if key=="s9":
        import reference_flow_gate as gate
        gate.export(gate.dataset(path,gate.SERIES),gate.SERIES,code/"out"/"flow-reference",workers=4)
    else:
        import reference_gate4 as gate
        series=gate.SERIES if key=="s10-first" else gate.ACTIVE
        gate.prior_certificate()
        gate.export(gate.gen.dataset(path,series),series,code/"out"/"exception-reference",workers=4)


def stage_source(cfg,workspace=WORK):
    require(workspace.resolve()==workspace and ROOT/"out" in workspace.parents and not workspace.exists(),
            "New verification workspace required")
    workspace.mkdir(parents=True)
    code=workspace/"p1"
    if cfg["key"] in FROZEN:
        files=frozen_files(workflows.benchmarks()["stages"][cfg["key"]])
        for k,raw in files.items():
            fresh(code/k,raw)
    else:
        archive=pkg.build_bytes()
        pkg.verify(archive)
        local.ready(workspace,archive)
    return code


def assemble(cfg,folder,incoming,identity):
    """Reject missing, duplicated, reordered and foreign partitions before MATLAB loads any MAT."""
    require(cfg["part"]==0 and cfg["parts"]>1,"Expected a join job")
    base=cfg["key"]+"-part-"
    expected=[base+str(j) for j in range(1,cfg["parts"]+1)]
    require(incoming.resolve()==incoming and sorted(p.name for p in incoming.iterdir())==sorted(expected),
            "Wrong partition set")
    all_names=[]
    commits={}
    attrs=set()
    for j,(name,roster) in enumerate(zip(expected,cfg["groups"],strict=True),1):
        directory=incoming/name
        require(directory.resolve()==directory and list(directory.iterdir())==[directory/(name+".zip")],
                "Unexpected artifact contents")
        summary,proof,raw=cross.envelope(cross.safe_bytes(directory/(name+".zip")),roster=roster)
        require(proof.get("schema")=="warehouse-ci/1" and proof["identity"]==identity and
                proof["key"]==cfg["key"] and proof["part"]==j and proof["parts"]==cfg["parts"] and
                all(summary[k]==cfg[k] for k in ("codeVersion","computeVersion","frameworkVersion","stage")),
                "Unrelated partition")
        attrs.add((summary["platform"],summary["matlabVersion"]))
        labels=[p["name"] for p in summary["probes"]]
        all_names.append(labels)
        inner=cross.unpack(raw)
        for job in labels:
            member=job+".mat"
            require(member not in commits,"Duplicate MAT")
            commits[member]=inner[member]
    ref.check_order(cfg["all"],all_names,cfg["terminal"])
    require(len(attrs)==1,"Inconsistent MATLAB hosts")
    for member,blob in commits.items():
        fresh(folder/member,blob)
    return len(commits)


def prepare(ident,part):
    token=live()
    cfg=configuration(ident,part)
    spec=workflows.benchmarks()
    stage=cfg["stage"]
    code=stage_source(cfg)
    if stage=="S17":
        directory=code/"warehouse-input"
        for label,detail in spec["history"]["cases"].items():
            link=spec["history"]["base"].rstrip("/")+"/"+label+".json"
            fresh(directory/(label+".json"),download(link,detail))
    elif stage=="S18":
        import reference_scenarios as cases
        cases.panels()
    else:
        payload=download(spec["input"]["direct"],spec["input"])
        if stage in local.PILOTS:
            fresh(code/"out"/"pilot_tuning.json",pilot(payload))
        else:
            path=WORK/"p1_data"/local.DATA_NAME
            fresh(path,payload)
            if stage in ("S9","S10"):
                prepare_reference(ident,path,code)
    count=0
    if part==0:
        count=assemble(cfg,code/"out"/stage/cfg["computeVersion"],WORK.parent/"incoming",token)
    cfg.update(identity=token,preloaded=count)
    fresh(WORK/"request.json",json.dumps(cfg,sort_keys=True).encode("ascii"))
    print("Prepared",ident,"worker",part,"checkpoints",len(cfg["selected"]),"verified prior",count)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compare",action="store_true")
    mode.add_argument("--project-history",type=Path)
    args=cli.parse_args()
    if args.project_history:
        project_history(args.project_history)
    else:
        print("Verified local historical MATLAB source trees and computation digests",check_snapshots())


if __name__=="__main__":
    main()
