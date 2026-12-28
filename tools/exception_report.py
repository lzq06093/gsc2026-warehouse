"""Validate an archived local S10 without altering its trial set or outcomes."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

import package_t1 as package
import run_local as local
import reference_gate4 as reference
import gate4_audit as audit
from flow_report import digest
from freeze_p1 import members, read_json, require

ROOT = package.ROOT
RELEASE = reference.RELEASE
COMPUTE = "cb80caf56a5ecc870"
REPEAT_COMPUTE = "cfcff680e49e8b682"
FIRST_ARCHIVE = "70be0a387eab3c9c3fc1e6dbf843b39722a92c9169ca442ddba1718524a573a6"
FIRST_CODE = "76582a4b3f7e19ae593ca55f87df17f1327034a915b10cc43d2e55cfd8d561f3"
FRAMEWORK = "fb74aeca1d133477c"
NAMES = list(reference.gen.NAMES)+["gate"]
REPORTS = ("p4_exceptions_runs.csv","p4_exceptions.json","p4_exceptions.md")


def attempt(computation):
    require(computation in (COMPUTE,REPEAT_COMPUTE),"Unknown S10 computation.")
    return reference.SERIES if computation==COMPUTE else reference.ACTIVE


def validate(summary,version,computation,expected=None):
    require(isinstance(summary,dict) and set(summary)==local.SUMMARY_FIELDS
            and version==RELEASE==summary["codeVersion"] and summary["stage"]=="S10"
            and summary["frameworkVersion"]==FRAMEWORK and computation==summary["computeVersion"] and computation in (COMPUTE,REPEAT_COMPUTE)
            and summary["selectionMode"]=="explicit" and summary["status"]=="COMPLETE"
            and summary["reviewRequired"] is True and isinstance(summary["previousStagesComplete"],bool)
            and all(type(summary[k]) is int and summary[k]>=0 for k in ("attempted","reused","remaining"))
            and summary["remaining"]==0 and summary["attempted"]+summary["reused"]==len(NAMES)
            and all(local.number(summary[k]) and summary[k]>=0 for k in ("priorSeconds","secondsBeforeExport"))
            and all(isinstance(summary[k],str) and summary[k] for k in ("matlabVersion","platform")),
            "Incomplete or incompatible S10 summary.")
    probes = summary["probes"]
    require(isinstance(probes,list) and len(probes)==len(NAMES),"Expected 51 S10 checkpoints.")
    seen = set()
    rows = []
    for p,name in zip(probes,NAMES,strict=True):
        require(isinstance(p,dict) and set(p)==local.RECORD_FIELDS and p["name"]==name and
                p["status"]=="passed" and not p["halted"] and p["diagnostic"]==""
                and local.number(p["seconds"]) and p["seconds"]>=0 and type(p["interruptions"]) is int
                and p["interruptions"] in (0,1) and isinstance(p["attemptId"],str)
                and p["attemptId"] and p["attemptId"] not in seen
                and all(p[k]==summary[k] for k in ("codeVersion","computeVersion","stage",
                                                    "frameworkVersion","matlabVersion","platform")),
                "Invalid S10 checkpoint "+name)
        seen.add(p["attemptId"])
        if name=="gate":
            break
        row = p["details"]
        require(set(row)=={"name","series","stalled","diagnostic","matched","difference","equal","repeat","data"}
                and row["name"]==name and row["series"]==attempt(computation) and
                all(type(row[k]) is bool for k in ("stalled","matched","equal")),"Invalid scenario "+name)
        rows.append(row)
        if row["stalled"]:
            require(row["diagnostic"] and not row["matched"] and not row["data"],"Invalid stall "+name)
            continue
        d = audit.replay(row["data"])
        require(row["diagnostic"]=="" and row["matched"]==(row["difference"]=="") and
                re.fullmatch(r"[a-f0-9]{64}",d["inputSha"]),"Trial evidence "+name)
        ids = [f"O{j:02d}-{k:03d}" for j,o in enumerate(d["report"]["orders"],1) for k in range(1,o["boxes"]+1)]
        require(ids==d["ids"] and len(ids)<=403 and sorted(d["arrivals"])==
                list(range(10,10*len(ids)+1,10)),"Physical input "+name)
        if name.startswith("a"):
            require(len(row["repeat"])==2 and all(re.fullmatch("[0-9a-f]{64}",h) for h in row["repeat"])
                    and row["equal"]==(row["repeat"][0]==row["repeat"][1]),"Repeat evidence "+name)
        else:
            require(not row["repeat"] and row["equal"],"Unexpected duplicate B run")
        require(d["conditions"]==audit.flow.conditions(d,row["matched"]),"Ordinary condition "+name)
        actual = audit.g.fault.conditions(d)
        actual[-1] = row["matched"]
        require(d["faultChecks"]==actual,"Recovery evidence "+name)
        if expected is not None:
            control = read_json((expected/(name+".json")).read_bytes())
            if row["matched"]:
                audit.check(row,control)
            else:
                # Check the independent comparison, including the stated mismatch.
                require(audit.disagrees(d,control),"Unsubstantiated mismatch "+name)
    gate = audit.verdict(rows)
    actual = dict(probes[-1]["details"])
    actual["failed"] = audit.seq(actual["failed"])
    require(gate==actual,"Gate does not follow from the 50 checkpoints")
    return gate


def code_check(proof):
    # Later warehouses may have another S10 computation. Validate the archived bytes.
    suffix = "" if attempt(proof["computeVersion"])==reference.SERIES else "_repeat"
    archive = ROOT/"dist"/f"p1_code_{RELEASE}{suffix}.zip"
    require(archive.resolve() == archive and archive.is_file(), "Missing original S10 code archive.")
    payload = archive.read_bytes()
    require(local.sha(payload) == proof["codeZipSha256"], "S10 code checksum mismatch.")
    with ZipFile(io.BytesIO(payload)) as code:
        require(len(code.namelist()) == len(set(code.namelist())) and code.testzip() is None, "Bad code ZIP.")
        manifest = read_json(code.read("stage_versions.json"))
        require(code.read("src/+rap/codeVersion.m") == version_text(manifest), "Wrong version labels.")
        require(local.sha(code.read(package.FROZEN)) == package.FROZEN_SHA, "Frozen plan changed.")
        for spec, label in ((manifest["framework"], FRAMEWORK), (manifest["stages"]["S10"], proof["computeVersion"])):
            h = hashlib.sha256()

            def add(x):
                h.update(len(x).to_bytes(8, "big"))
                h.update(x)

            if "revision" in spec:
                add(b"revision")
                add(str(spec["revision"]).encode("ascii"))
            for path in spec["files"]:
                add(path.encode("utf-8"))
                add(code.read(path))
            require(h.hexdigest() == spec["sha256"] and label == spec.get("computeVersion", spec.get("version"))
                    and h.hexdigest()[:16] == label[1:], "Archived S10 dependencies changed.")


def version_text(manifest):
    text = package.code_version_text(manifest)
    return text.replace('value = "'+package.RELEASE+'";', 'value = "'+RELEASE+'";').encode("ascii")


def open_bundle(bundle):
    require(bundle.resolve() == bundle.absolute() and bundle.is_file(), "Missing or redirected bundle.")
    with ZipFile(bundle) as outer:
        names = members(outer)
        require(len(names) == 4 and "SHA256SUMS.txt" in names, "Invalid S10 evidence members.")
        checks = outer.read("SHA256SUMS.txt").decode("ascii").splitlines()
        require(sorted(checks) == sorted(local.sha(outer.read(n))+"  "+n for n in names-{"SHA256SUMS.txt"}),
                "S10 checksum mismatch.")
        records = [n for n in names if n.startswith("run-") and n.endswith(".json")]
        require(len(records) == 1, "Missing S10 run.")
        proof = read_json(outer.read(records[0]))
        run, archive = proof["run_id"], proof["result_zip"]
        require(names == {f"run-{run}.json", f"batch-{run}.log", archive, "SHA256SUMS.txt"}
                and archive.startswith(f"results_{RELEASE}_S10_") and archive.endswith("_JST.zip"),
                "Run and archive identity mismatch.")
        require(proof["stage"] == "S10" and proof["computeVersion"] in (COMPUTE,REPEAT_COMPUTE) and proof["codeVersion"] == RELEASE
                and proof["local_dev_check"] is True and proof["s10_complete"] is True
                and proof["timed_out"] is False and proof["official"] is False and proof["reasons"] == []
                and local._number_equals(proof["matlab_exit"], 0)
                and proof["regression"]==reference.prior_certificate()
                and proof["inputSha256Before"] == proof["inputSha256After"] == local.DATA_SHA256,
                "Expected completed local S10 evidence with unchanged input.")
        code_check(proof)
        with ZipFile(io.BytesIO(outer.read(archive))) as inner:
            names = members(inner)
            require("summary.json" in names and local.DATA_NAME not in names, "Bad S10 result list.")
            summary = read_json(inner.read("summary.json"))
    require(summary["resultZip"] == archive and all(proof[k] == summary[k] for k in
            ("stage", "codeVersion", "computeVersion", "matlabVersion", "platform", "previousStagesComplete")),
            "Result and run metadata differ.")
    gate = validate(summary, RELEASE, proof["computeVersion"])
    require(proof["gate"]==gate, "S10 report disagrees with checkpoints.")
    return summary, gate


def rebuild(bundle):
    summary,gate = open_bundle(bundle)
    target = ROOT/"out"/("exception-verify-"+local.now().strftime("%Y%m%d-%H%M%S-%f-JST"))
    raw = ROOT/"data"/"raw"/local.DATA_NAME
    series = attempt(summary["computeVersion"])
    reference.export(reference.gen.dataset(raw,series),series,target)
    validate(summary,RELEASE,summary["computeVersion"],target)
    require(local.file_digest(raw)==local.DATA_SHA256,"Source changed")
    print("Rebuilt all 50 S10 controls, qualified",gate["qualified"],"failed",gate["failed"])


def compact(row,checks):
    info = dict(name=row["name"],checks=checks,failed=[j for j,q in enumerate(checks,1) if not q])
    if row["stalled"]:
        return dict(info,stalled=True,diagnostic=row["diagnostic"])
    d = audit.normalize(row["data"])
    r = d["report"]
    f = r.get("faults",{})
    change = r.get("changes",{})
    places = [int(line.split("|")[1]) for line in d["events"] if "|Place|" in line]
    details = dict(info,stalled=False,ranks=d["plan"]["ranks"],removed=d["plan"]["removed"],method=d["method"],
        seed=d["plan"]["seed"],knownS=d["plan"]["knownS"],inputSha=d["inputSha"],repeat=row["repeat"],
        script=d["script"],boxes=len(d["ids"]),shipped=d["states"].count("Shipped"),
        endS=r["endS"],lastPlaceS=max(places,default=0),events=len(d["events"]),jobs=len(d["jobs"]),
        eventSha=digest(d["events"]),jobSha=digest(d["jobs"]),deckSha=digest(d["decks"]),
        trackSha=digest(d["tracks"]),rounds=max(d["rounds"],default=0),maxQuietS=d["progress"]["quietS"],
        maxWalkingS=d["progress"]["movingS"],calls=f.get("calls",{}),staffMoves=f.get("manualMoves",0),
        held=f.get("held",[]),kept=change.get("keptCount",0),dropped=change.get("droppedCount",0),
        labelReductions=[z["boxId"] for z in d["labels"]],requests=[
            [q["boxId"],q["timeS"],q["stage"],q["state"],q["endedS"]] for q in d["requests"]],
        audit={k:d["checks"][k] for k in ("lost","duplicate","collisions","unstable","mismatches","firstBadS")},
        difference=row["difference"])
    if "fair" in d:
        a = d["fair"]
        details.update(pallets=a["pallets"],erc=a["erc"],posesSha=digest(sorted(audit.seq(a["poses"]))))
    if "side" in d:
        items = audit.flow.matrix(d["side"]["items"])
        details.update(sideSent=sum(t[0]==11 for t in items),sideReturned=sum(t[0]==8 for t in items),
                       sideEndS=d["side"]["endS"])
    if row["series"]==reference.ACTIVE:
        moves = audit.diversions(d,[v.split("|") for v in d["events"]])
        details["receiptVerified"] = moves is not None
        details["ordinarySent"] = details["shipped"]
        details["diversions"] = []
        details["combinedEndS"] = max(details["endS"],details.get("sideEndS",0))
        for i,box in enumerate(audit.seq(d.get("side",{}).get("sentAsItem",[]))):
            k = d["ids"].index(box)
            index = i+sum(v.startswith("side|") for v in d["script"])
            record = items[index]
            state = (moves or {}).get(box)
            details["diversions"].append(dict(box=box,reason=d["rejected"][k],at=d["arrivals"][k],
                status=state,loaded=record[3],finished=record[4]))
            details["shipped"] += int(state==audit.g.wide.SENT)
    return details


def documents(summary,gate):
    rows = [compact(p["details"],v) for p,v in zip(summary["probes"][:-1],gate["a"]+gate["b"],strict=True)]
    repeat = summary["computeVersion"]==REPEAT_COMPUTE
    data = dict(schema="exception/1",release=RELEASE,series=attempt(summary["computeVersion"]),
                compute=summary["computeVersion"],official=False,
                gate=gate,legacy=reference.prior_certificate(),rows=rows)
    csv_file = io.StringIO(newline="")
    writer = csv.writer(csv_file,lineterminator="\n")
    fields = ["name","stalled","method","seed","knownS","boxes","shipped","events","jobs","lastPlaceS","endS",
              "maxQuietS","maxWalkingS","rounds","staffMoves","kept","dropped","inputSha"]
    if repeat:
        data.update(schema="exception/2",seenOrders=True,firstArchiveSha256=FIRST_ARCHIVE)
        fields.extend(["ordinarySent","combinedEndS","receiptVerified"])
    writer.writerow(fields+["passed","failedConditions"])
    lines = ["# Exception gate | Local development","","Local verdict is **"+
             ("qualified" if gate["qualified"] else "not qualified")+"**. This was not an official verification.",
             "","Methods share the input schedule. Finishing times are descriptive observations only. "
             "They do not establish a research result. Ranks identify positions in the gate group. "
             "Zero denotes a separate synthetic heavy order. A repeated attempt reuses the same observed orders.",
             "","The scanner reduction rule requires three scans, confirmed removal and an issue-pallet deposit. "
             "Edit-only shipment equality, excluding scanner reductions from the allowed deductions, fails in " +
             (", ".join(f"B{i:02d}" for i,ok in enumerate(gate["editOnly"],1) if not ok) or "no trials")+".",
             "","Both versions of all 20 gate-three histories retained their 80 hashes per configuration. "
             "See the companion JSON for individual digests, withdrawals, scripts, closures and outcomes.",
             "","| Trial | Last place (s) | End (s) | Boxes | Sent | Recalls | Label reductions | Staff calls | Moves | Failed checks |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    if repeat:
        lines[0] = "# Exception gate | Second local assessment"
        lines[3:3] = ["","This reuses the same 80 previously seen gate orders. The "
                      "[first assessment](p4_exceptions.md) failed B06. The new prefixes are 202720 and 202721. "
                      "All scenarios use the automatic v37 fallback for eligible screens. Sent includes verified "
                      "departures of screened boxes and excludes additional synthetic aisle items. End is the "
                      "ordinary clock. The CSV also records the combined end time."]
    for row in rows:
        failed = " ".join(map(str,row["failed"]))
        writer.writerow([row.get(k,"") for k in fields]+[not failed,failed])
        fields_out = [row["name"]]+[row.get(k,"-") for k in ["lastPlaceS","endS","boxes","shipped"]]
        fields_out += [len(row.get("requests",[])),len(row.get("labelReductions",[])),
                       sum(row.get("calls",{}).values()),row.get("staffMoves",0),failed or "-"]
        lines.append("| "+" | ".join(map(str,fields_out))+" |")
    if repeat:
        lines += ["","## Screened freight","","| Trial | ID | Reason | Arrival | Load | Finish | Receipt |",
                  "|---|---|---|---:|---:|---:|---|"]
        for r in rows:
            for item in r.get("diversions",[]):
                state = {audit.g.wide.SENT:"Depart",audit.g.wide.RETURNS:"Return"}.get(item["status"],"Failed")
                lines.append("| "+r["name"]+" | {box} | {reason} | {at} | {loaded} | {finished} | ".format(**item)+state+" |")
    lines += ["","## Interpretation","",
              "A checks shared input, placement identity on unperturbed groups, automated fulfillment, "
              "and bounded repeatable negotiation. B checks completion, physical audits, pre-load requests, "
              "staff accounting, shipment reconciliation and exact independent agreement.",
              "","These 50 local trials and the regression controls do not prove general progress."]
    return (csv_file.getvalue().encode("ascii"),(reference.encode(data)+"\n").encode("ascii"),
            ("\n".join(lines)+"\n").encode("ascii"))


def process(bundle, write):
    summary, gate = open_bundle(bundle)
    payloads = documents(summary, gate)
    names = REPORTS
    if summary["computeVersion"]==REPEAT_COMPUTE:
        names = [n.replace("p4_exceptions","p4_exceptions_repeat") for n in REPORTS]
    paths = [ROOT/"results"/name for name in names]
    require(all(len(b) <= 131072 for b in payloads), "Report too large.")
    require(all(p.resolve() == p for p in paths), "Redirected report destination.")
    if write:
        require(not any(p.exists() for p in paths), "Never overwrite a exception report.")
        for path, raw in zip(paths, payloads, strict=True):
            with path.open("xb") as f:
                f.write(raw)
    else:
        for path, raw in zip(paths, payloads, strict=True):
            require(path.read_bytes() == raw, f"Report mismatch: {path.name}")
    print(f"S10 {RELEASE} {summary['computeVersion']} reports={'written' if write else 'identical'} "
          f"qualified={gate['qualified']} failed={gate['failed']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", type=Path)
    mode.add_argument("--compare", type=Path)
    args = parser.parse_args()
    process(args.write or args.compare, args.write is not None)


if __name__ == "__main__":
    main()
