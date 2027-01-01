"""Independent record checks for local rehearsal and manual verification."""
from __future__ import annotations

from collections import Counter
import csv
import io
import json
import zipfile

from ci_inputs import ROOT,configuration,read_s7,validate_bytes
import ci_workflows as plan
from ci_diagnostics import require_verdict
import compare_platforms as cross
from freeze_p1 import require
import package_t1 as pkg
import run_local as local

KEYS = ("s6","s7","s9","s10-first","s10-repeat")
PUBLIC = {"s6":"p1_gate","s7":"p2_recall","s9":"p3_flow","s10-first":"p4_exceptions",
          "s10-repeat":"p4_exceptions_repeat"}


def saved(key):
    return cross.read_json((ROOT/"results"/(PUBLIC[key]+".json")).read_bytes())


def gate_one(s,old):
    import gate_report as report
    labels,rule = local.gate_catalog()
    lines = io.StringIO(newline="")
    write = csv.writer(lines,lineterminator="\n")
    write.writerow(report.HEADER)
    rows=[x["details"] for x in s["probes"][:-1]]
    keys=[q["orderId"] for q in rows]
    require(len(set(keys))==len(keys)==200,"Gate 1 unique orders")
    for i,r in enumerate(rows,1):
        require(r["configId"]==labels and r["issueCounts"]==[0]*17 and
                len(r["pallets"])==len(r["erc"])==17 and all(type(k) is int and k>0 for k in r["pallets"])
                and all(cross.valid_time(k) for k in r["erc"]),"Gate 1 order or issues")
        write.writerows((i,k,v,z) for k,v,z in zip(labels,r["pallets"],r["erc"],strict=True))
    measured=lines.getvalue().encode("ascii")
    original=(ROOT/"results"/report.CSV).read_bytes()
    report.compare_measurements(original,measured)
    source=old["source"]
    proposed=dict(source,csvSha256=local.sha(measured))
    a=report.calculate(original,source,details=True)
    b=report.calculate(measured,proposed,details=True)
    report.compare_calculations(a,b)
    # Preserve the order keys from the private record only in memory.
    results=local.gate_comparisons(local.gate_table(rows),labels,rule,keys)
    declared=s["probes"][-1]["details"]["comparisons"]
    require(len(declared)==4 and all(local.comparison_matches(x,y) for x,y in zip(declared,results,strict=True)),
            "Gate 1 comparison records")
    return local.gate_conditions(results,0)


CLEARANCES=("linkMm","linkHeldMm","linkLinkMm","carryMm")


def check_clearances(rows,reference):
    """Match every recall by scenario and one-based call index, including top-down calls."""
    import gate4_audit as audit
    require(isinstance(reference,list),"Missing S10 clearance table")
    index=0
    for row in rows:
        require(type(row.get("data")) is dict and "calls" in row["data"],"Missing S10 recall list")
        for ordinal,call in enumerate(audit.seq(row["data"]["calls"]),1):
            require(index<len(reference),"Missing S10 clearance row")
            saved=reference[index]
            index+=1
            require(type(saved) is dict and saved.get("name")==row["name"] and
                    type(saved.get("call")) is int and saved["call"]==ordinal,"S10 clearance order")
            require(type(call) is dict and type(call.get("audit")) is dict,"Missing S10 recall audit")
            values=call["audit"]
            if call.get("topDown") is True:
                # Top-down recalls have no arm trajectory or corresponding distances.
                require(set(saved)=={"name","call"} and not set(CLEARANCES).intersection(values),
                        "Unexpected top-down clearance")
                continue
            require(set(saved)=={"name","call",*CLEARANCES},"S10 clearance fields")
            for field in CLEARANCES:
                require(cross.finite(values.get(field)) and cross.finite(saved[field]) and
                        abs(values[field]-saved[field])<=1e-7,
                        f"S10 {row['name']} call {ordinal} {field} differs")
    require(index==len(reference),"Extra S10 clearance row")


def s10_rows(key,rows,actual,known):
    """Check the local pair separately from the cross-platform projection."""
    tables=cross.read_json(pkg.read_member("ci/gate4_distances.json"))
    require(set(tables)=={"s10-first","s10-repeat"},"S10 clearance inventory")
    check_clearances(rows,tables[key])
    matches=total=0
    for i,(row,current,saved_row) in enumerate(zip(rows,actual,known,strict=True)):
        name=row["name"]
        digest=cross.repeat_digest(row,name)
        if digest is not None:
            require(current.get("repeat")==row["repeat"],"S10 repeat projection "+name)
            historical=cross.repeat_digest(dict(equal=True,repeat=saved_row.get("repeat")),name)
            matches+=digest==historical
            total+=1
            current,saved_row=cross.without_repeat(current),cross.without_repeat(saved_row)
        cross.inspect_value(current,saved_row,"S10",f"{key}[{i}]",Counter())
    require(total==30,"S10 repeat coverage")
    return f"{matches}/{total}"


def replay(key,summary,expected=None):
    """Rebuild the decision, compare it against the saved ledger and retain failed conditions."""
    import recall_report as recall
    import flow_report as flow
    import exception_report as fault
    cfg=configuration(key,1)
    cross.validate_summary(summary)
    require(summary["stage"]==cfg["stage"] and summary["computeVersion"]==cfg["computeVersion"],
            "Archived calculation mismatch")
    old=saved(key)
    version,stamp=summary["codeVersion"],summary["computeVersion"]
    if key=="s6":
        gate=gate_one(summary,old)
        require(set(gate)==set(old["gate"]) and all((abs(v-old["gate"][k])<=1e-9 if k=="looseBootstrapHigh"
                else type(v) is type(old["gate"][k]) and v==old["gate"][k]) for k,v in gate.items()),"Gate 1 saved verdict")
        return dict(checkpoints=201,observations=200,settings=3400,
                    conditions2to4=gate["conditions2to4"],violations=gate["violations"],
                    upper=gate["looseBootstrapHigh"])
    if key=="s7":
        actual=[p["details"] for p in summary["probes"][6:-1]]
        gate=recall.verdict(actual)
        require(gate==old["gate"]==summary["probes"][-1]["details"],"Gate 2 outcome")
        for r,known in zip(actual,old["runs"],strict=True):
            cross.inspect_value(recall.public_row(r),known,"S7","S7 episode",Counter())
        return dict(checkpoints=27,observations=20,qualified=gate["qualified"],
                    automatic=gate["done"],lowerRequired=7,conditions=gate["conditions"])
    if key=="s9":
        gate=flow.validate(summary,version,stamp,expected)
        actual=[flow.row_details(p["details"]) for p in summary["probes"][:-1]]
    else:
        gate=fault.validate(summary,version,stamp,expected)
        actual=[fault.compact(p["details"],marks) for p,marks in
                zip(summary["probes"][:-1],gate["a"]+gate["b"],strict=True)]
    require(gate==old["gate"],"Different gate result")
    # JSON round-trip normalizes tuples from the report projections, preserving order.
    actual=json.loads(json.dumps(actual,allow_nan=False))
    decision=dict(checkpoints=len(summary["probes"]),observations=len(actual),qualified=gate["qualified"],
                  series=gate["series"],failed=gate["failed"])
    if summary["stage"]=="S10":
        rows=[p["details"] for p in summary["probes"][:-1]]
        decision["repeatMatches"]=s10_rows(key,rows,actual,old["rows"])
    else:
        cross.inspect_value(actual,old["rows"],summary["stage"],key,Counter())
    return decision


def public_note(key,judgement,where):
    lines=["# "+key.upper()+" | "+where,"",
        "This is a verification record. Historical decisions and source data are unchanged.","",
        "| Field | Observed |","|---|---|"]
    for name,value in judgement.items():
        if name=="ample":
            value={"ranks":len(value),"cases":sum(len(x["cases"]) for x in value)}
        display=json.dumps(value,ensure_ascii=True,allow_nan=False).replace("|","\\|")
        lines.append(f"| {name} | {display} |")
    if key=="s6":
        lines.extend(["","The recorded numerical gate covers conditions 2 through 4. The other gate review remains separate."])
    if "repeatMatches" in judgement:
        lines.extend(["","repeatMatches counts A trials whose digest matches the saved Windows digest.",
                      "Both executions on this host must agree. The cross-platform count is informational."])
    if key=="s10-first":
        lines.extend(["","Keep the first assessment, including its failed B06."])
    if key=="s10-repeat":
        lines.extend(["","This assessment reused previously observed ranks."])
    return ("\n".join(lines)+"\n").encode("ascii")


def replay_archive(key,blob):
    require(key in KEYS,"Rehearsal stage")
    cfg=plan.benchmarks()["stages"][key]
    spec=cfg["evidence"]
    validate_bytes(blob,spec)
    summary,proof,raw=cross.envelope(blob)
    require(proof["codeZipSha256"]==spec["code"] and summary["codeVersion"]==cfg["source"] and
            summary["computeVersion"]==cfg["calculation"] and summary["stage"]==cfg["stage"],"Source evidence")
    require(cross.compare(summary,cross.inner(raw)[0])["sameHostLabel"],"Archive content")
    decision=replay(key,summary)
    return dict(archiveSha256=spec["sha256"],stage=summary["stage"],version=summary["computeVersion"],
                status=summary["status"],**decision)


def verify_settings(s):
    import reference_pallet as pallet
    frozen=pallet.frozen()
    want=frozen["methods"]
    result=s["probes"][-1]["details"]
    require(result["simpleRule"]==frozen["simpleRule"] and len(result["choices"])==len(want),"Simple rule")
    for actual,prior in zip(result["choices"],want,strict=True):
        require(all(actual[k]==prior[k] for k in ("configIds","method","tiedCount")) and
                abs(actual["meanErc"]-prior["meanErc"])<=1e-9,"Changed tuning selection")


def verify_gate_costs(s,raw,expected):
    """Run only in the future public worker. Repack all 17 options for each S6 order in Python."""
    import reference_pallet as pallet
    import reference_orders as orders
    document=json.loads(raw)
    treated=0
    for index,(p,key) in enumerate(zip(s["probes"][:-1],expected["orders"],strict=True),1):
        contents=document[key["orderId"]]["item_sequence"]
        cartons=[contents[str(j)] for j in range(1,1+len(contents))]
        boxes=[(*map(int,orders.dimensions(b)),b["weight/kg"]) for b in cartons]
        results=pallet.configurations(boxes,50+index,rates=(3,))
        q=p["details"]
        require(len(results)==len(q["configId"])==17 and
                [z[0] for z in pallet.catalog()]==q["configId"],"Gate 1 recomputation size or order")
        for j,(count,cost) in enumerate(zip(q["pallets"],q["erc"],strict=True)):
            n,v,_=results[3,j]
            require(n==count and abs(v-cost)<=1e-9,"Gate 1 Python placement disagreement")
            treated+=1
    require(treated==3400,"Incomplete Python placements")


def validate_simulation(s,code):
    import reference_execution as ex
    info=plan.benchmarks()["history"]["cases"]
    source={key:cross.read_json(validate_bytes((code/"warehouse-input"/(key+".json")).read_bytes(),spec))
            for key,spec in info.items()}
    source.update({name:ex.synthetic(i) for i,name in enumerate(ex.NAMES[:4],1)})
    seen=0
    for i,p in enumerate(s["probes"],1):
        rows=list(ex.confirm(source[p["name"]],p["details"],i))
        require(len(rows)==2 and all(cross.HASH.fullmatch(z["poseSha"]) for _,_,z in rows) and
                sum(z["simS"]+z["loopS"] for _,_,z in rows)<=p["seconds"]+1e-6,"E7 evidence")
        seen+=len(rows)
    require(seen==14,"E7 count")


def verify_sessions(cfg,s,code,files):
    """Verify the original sequence of fresh sessions. Reject retries, imports and gaps."""
    require(len(files)<=len(cfg["selected"]) and {f.name for f in code.glob("results_*.zip")}==set(files),
            "Unexpected session set")
    done=cfg["preloaded"]
    if cfg["part"]==0:
        require(len(files)==1,"Repeated join")
    receipts=[]
    seconds=0.
    lastlog=[]
    for j,file in enumerate(files,1):
        blob=cross.safe_bytes(code/file)
        packet=cross.unpack(blob)
        q=cross.read_json(packet["summary.json"])
        log=list(csv.DictReader(io.StringIO(packet["session_log.csv"].decode("utf-8-sig"))))
        require(set(q)==local.SUMMARY_FIELDS and all(q[k]==s[k] for k in cross.META) and q["resultZip"]==file
                and q["selectionMode"]=="explicit" and q["reviewRequired"] is True and not q["logWarnings"]
                and q["status"]==("COMPLETE" if j==len(files) else "CONTINUE") and
                type(q["reused"]) is int and q["reused"]==done and type(q["attempted"]) is int
                and (q["attempted"]>0 or (cfg["part"]==0 and not cfg["terminal"] and q["attempted"]==0))
                and abs(q["priorSeconds"]-seconds)<1e-6 and cross.valid_time(q["secondsBeforeExport"]),
                "Unexpected session progression")
        done+=q["attempted"]
        require(done<=len(cfg["selected"]) and q["remaining"]==len(cfg["selected"])-done and
                len(q["probes"])==len(cfg["selected"]) and q["probes"][:done]==s["probes"][:done]
                and all(z is None or z==[] for z in q["probes"][done:]),"Checkpoint history differs")
        require(len(log)==j and log[:-1]==lastlog and log[-1]["status"]==q["status"] and
                log[-1]["stage"]==q["stage"] and log[-1]["compute_version"]==q["computeVersion"] and
                log[-1]["code_version"]==q["codeVersion"] and log[-1]["matlab_version"]==q["matlabVersion"]
                and all(int(log[-1][k])==q[k] for k in ("attempted","reused","remaining"))
                and abs(float(log[-1]["seconds"])-q["secondsBeforeExport"])<=.000501,"Session log mismatch")
        lastlog=log
        seconds+=float(log[-1]["seconds"])
        receipts.append(dict(sha256=local.sha(blob),fresh=q["attempted"],prior=q["reused"],left=q["remaining"]))
    require(done==len(cfg["selected"]) and not any(p["interruptions"] for p in s["probes"]),"Incomplete or retried job")
    return receipts


def continued_gate(s,expected,sessions):
    """Check a single CI job spanning automatic budget boundaries without rewriting its last summary."""
    stage=s["stage"]
    require(stage in ("S5","S6") and len(sessions)>1 and sessions[0]["prior"]==0 and
            sum(x["fresh"] for x in sessions)==len(s["probes"]) and s["priorSeconds"]>0 and
            s["reused"]==sessions[-1]["prior"],"Not a complete cold-start history")
    labels=local.gate_catalog()[0] if stage=="S6" else list(local.reference_compare.LABELS)
    rows=[p["details"] for p in s["probes"][:-1]]
    require(len(rows)==len(expected["orders"])==(200 if stage=="S6" else 50),"Gate roster")
    for d,want in zip(rows,expected["orders"],strict=True):
        require(set(want)==set(local.IDENTITY) and set(d)==set(want)|{"configId","issueCounts","seconds","pallets","erc"}
                and all(local.equal_value(d[k],want[k]) for k in want) and d["configId"]==labels and
                local.vector(d["seconds"],len(labels),lambda v:cross.finite(v) and v>0)
                and local.vector(d["issueCounts"],len(labels),lambda v:cross.finite(v) and v==0)
                and local.vector(d["pallets"],len(labels),lambda v:cross.finite(v) and v>0 and v==int(v))
                and local.vector(d["erc"],len(labels),cross.valid_time),"Changed row across sessions")
    final=s["probes"][-1]["details"]
    if stage=="S5":
        require(local.tuning_matches(final,rows),"Different tuning outcome")
    else:
        require(set(final)=={"comparisons"},"Unexpected gate receipt")
        expected_results=local.gate_comparisons(local.gate_table(rows),labels,local.gate_catalog()[1],
                                                 [row["orderId"] for row in rows])
        require(len(final["comparisons"])==len(expected_results)==4 and all(
            local.comparison_matches(a,b) for a,b in zip(final["comparisons"],expected_results,strict=True)),
            "Different gate calculation")


def verify_worker(cfg,s,code,sessions):
    stage=cfg["stage"]
    require(all(cfg[k]==s[k] for k in ("stage","computeVersion","frameworkVersion","codeVersion")),
            "Unexpected stage identity")
    require(s["platform"]=="GLNXA64" and "R2026b" in s["matlabVersion"],"Expected Linux R2026b")
    if cfg["part"]==0:
        require(s["reused"]==cfg["preloaded"] and s["attempted"]==len(cfg["terminal"]),
                "A join must never reevaluate an input")
    partial=cfg["parts"]>1 and cfg["part"]!=0
    checks={}
    if cfg["key"] in ("s12-current","s13-current"):
        import ci_pilots
        checks=ci_pilots.verify(cfg,s,code)
    if partial:
        require(s["attempted"]+s["reused"]==len(cfg["selected"]),"Partition completeness")
        return dict(stage=stage,part=cfg["part"],parts=cfg["parts"],count=len(cfg["selected"]),partial=True,**checks)
    if stage=="S8":
        import cell_report
        # The physical input was checked by finish. Only verified S7 can supply the trajectories.
        digest,source=read_s7(code.parent.parent/"incoming",cfg["identity"])
        require(cfg.get("s7Sha256")==digest,"S7 artifact changed after preparation")
        cell_report.validate(s,s["codeVersion"],verified_s7=source)
        require(all(p["details"]["matched"] is True for p in s["probes"][5:]),"S8 simulation outside limits")
        return dict(stage=stage,checkpoints=len(s["probes"]),scope="verification",s7Sha256=digest)
    if stage in ("S9","S10"):
        expected=code/"out"/("flow-reference" if stage=="S9" else "exception-reference")
        return replay(cfg["key"],s,expected)
    if stage=="S17":
        validate_simulation(s,code)
        return dict(verifiedExecutionPairs=7)
    if stage=="S18":
        import weak_spot_report as report
        import reference_scenarios as cases
        if cfg["key"]=="s18-current":
            proposals=cases.panels()
            require(s["computeVersion"]==plan.benchmarks()["stages"]["s18-current"]["calculation"] and
                    [p["name"] for p in s["probes"]]==list(cases.JOBS),"Current E6 roster or calculation")
            for p in s["probes"]:
                name=p["name"]
                spec=proposals[name[:-2]][int(name[-2:])-1]
                elapsed=report.actual(name,p["details"],spec)
                require(p["seconds"]>0 and p["seconds"]+1e-5>=elapsed,"Inconsistent E6 host times")
        else:
            report.validate(s,s["codeVersion"],s["computeVersion"],dict(cases.HASHES))
        return dict(attempts=len(s["probes"]),group="synthetic")
    if stage in local.PILOTS:
        import reference_pallet as p
        buf=(code/"out"/"pilot_tuning.json").read_bytes()
        require(local.sha(buf)==p.TUNING_SHA,"Pilot manifest")
        expected=[len(row["boxes"]) for row in cross.read_json(buf)["orders"]]
    else:
        raw=code.parent/"p1_data"/local.DATA_NAME
        expected=local.preflight(raw,stage)
    if (stage,cfg["key"]) in (("S12","s12"),("S13","s13")):
        # Historical timers refer to the original portfolios at v46.
        # Preserve those sources for replay independently of new pilots.
        import pallet_report as archived
        archived.validate(s,stage,archived.STAMPS[stage],expected,archived.RELEASE)
    elif stage in ("S14","S15","S16"):
        import flow_pilot_report as archived
        require(cfg["key"]==stage.lower() and s["codeVersion"]==archived.RELEASE and
                s["computeVersion"]==archived.STAMPS[stage],"Unexpected warehouse pilot snapshot")
        archived.validate(s,stage,archived.STAMPS[stage],expected,archived.RELEASE)
    elif stage in ("S5","S6") and len(sessions)>1:
        continued_gate(s,expected,sessions)
    else:
        check=local.judge(s,s["codeVersion"],expected,stage)
        require_verdict(check,"Python stage check failed "+stage)
    if stage=="S5":
        verify_settings(s)
    if stage=="S6":
        verify_gate_costs(s,raw.read_bytes(),expected)
    if stage in ("S6","S7"):
        return replay(cfg["key"],s)
    return dict(stage=stage,checkpoints=len(s["probes"]),scope="pilot" if stage in local.PILOTS else "verification",**checks)


def zip_items(items):
    payload=io.BytesIO()
    content={**items,"SHA256SUMS.txt":cross.checksums(items)}
    with zipfile.ZipFile(payload,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in sorted(content):
            require(cross.ZIP_NAME.fullmatch(name) and content[name],"Empty or malformed file name")
            member=zipfile.ZipInfo(name,date_time=pkg.ZIP_TIME[pkg.RELEASE])
            z.writestr(member,content[name],compress_type=zipfile.ZIP_DEFLATED)
    raw=payload.getvalue()
    cross.check_checksums(cross.unpack(raw))
    return raw


def stage_bundle(summary,payload,cfg,decision):
    raw={k:summary[k] for k in cross.META}
    raw.update(schema="warehouse-ci/1",result_zip=summary["resultZip"],resultSha256=local.sha(payload),
               verified=True,identity=cfg["identity"],key=cfg["key"],part=cfg["part"],parts=cfg["parts"],
               group="pilot" if cfg["stage"] in local.PILOTS else "verification",decision=decision)
    receipt=(json.dumps(raw,indent=2,allow_nan=False)+"\n").encode("ascii")
    blob=zip_items({"run-verified.json":receipt,"report.md":public_note(cfg["key"],decision,"Manual verification"),
                    summary["resultZip"]:payload})
    cross.envelope(blob,roster=cfg["selected"])
    return blob
