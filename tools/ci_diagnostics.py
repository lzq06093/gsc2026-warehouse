"""Redacted reasons and bounded, explicitly unverified MATLAB diagnostics."""
from __future__ import annotations

import json
from pathlib import PureWindowsPath
import re
from traceback import walk_tb

import compare_platforms as cross
import reference_ci as ref
import run_local as local
from freeze_p1 import require


def public_reason(value):
    """Retain the check and its field, but never echo paths, order keys or tracebacks."""
    if not isinstance(value,str) or not value.strip():
        return "Unspecified verification failure"
    text=" ".join(value.split())
    # Paths can contain spaces. Drop the rest of the line from the first path token.
    text=re.sub(r"\S*[/\\].*","[path]",text)
    text=re.sub(r"(?i)\border[\s_-]*(?:id|number|key)\b\s*[:=#]?\s*['\x22]?[^\s,;]+",
                "order [redacted]",text)
    text=re.sub(r"(?i)\border\s*[#:=]?\s*\d+\b","order [redacted]",text)
    # Consume a whole decimal first. Bare long digit runs still include zero-padded identifiers.
    text=re.sub(r"(?<![\w.])(?:0|[1-9]\d*)?\.\d+(?:[eE][+-]?\d+)?(?!\w)|\d{5,}",
                lambda m:m[0] if "." in m[0] else "[redacted]",text)
    return text.replace("::",": ")[:400]


class StageFailure(ValueError):
    """Carry the independent judge's reasons through the artifact writer."""
    def __init__(self,message,reasons):
        self.reasons=[public_reason(r) for r in reasons] or [public_reason(message)]
        super().__init__(message+" - "+" | ".join(self.reasons))


def require_verdict(verdict,message):
    if not verdict["local_dev_check"] or verdict["reasons"]:
        raise StageFailure(message,verdict["reasons"])


def error_location(exc):
    """Prefer the deepest verifier call over a standard library file operation."""
    if exc.__traceback__ is None:
        return ""
    here=PureWindowsPath(__file__).parent
    own=None
    for frame,line in walk_tb(exc.__traceback__):
        code=frame.f_code
        # Parse both slash styles even when a diagnostic is processed on Linux.
        path=PureWindowsPath(code.co_filename)
        last=path.name,line,code.co_name
        if path.parent==here:
            own=last
    name,line,function=own or last
    return f" at {public_reason(name)}:{line} in {public_reason(function)}"


def failure_record(identity,step,stage,exc):
    if isinstance(exc,StageFailure):
        reasons=exc.reasons
    elif isinstance(exc,ValueError):
        reasons=[public_reason(str(exc))]
    else:
        # File-system and process exceptions frequently include absolute paths.
        reasons=[type(exc).__name__+error_location(exc)]
    return dict(identity=identity,step=step,stage=stage,status="unverified",verified=False,
                error=type(exc).__name__,reasons=reasons)


def result_archive(root,work,stage):
    """Find the final export, never a dataset, code archive, imported checkpoint or prior result."""
    folder=root if stage=="S1" else work/"p1"
    require(folder.is_dir() and folder.resolve()==folder,"Invalid result folder")
    pointer=work/"result-name.txt"
    if stage!="S1" and pointer.exists():
        require(pointer.resolve()==pointer and pointer.is_file() and pointer.stat().st_size<=131072,
                "Invalid result list")
        name=pointer.read_text(encoding="utf-8-sig").splitlines()[-1]
    else:
        # A MATLAB failure can precede result-name.txt. Use only this stage's fresh exports.
        candidates=sorted(folder.glob("results_*_"+stage+"_*.zip"))
        name=candidates[-1].name
    require(cross.ZIP_NAME.fullmatch(name) and name.endswith(".zip") and ".." not in name,
            "Invalid diagnostic name")
    path=folder/name
    require(path.is_file() and path.resolve()==path and 0<path.stat().st_size<=cross.LIMIT//2,
            "Invalid diagnostic size or path")
    raw=cross.safe_bytes(path)
    items=cross.unpack(raw)
    required={"summary.json","session_log.csv","notes.txt","errors.txt"}
    require(required<=items.keys(),"Missing diagnostic files")
    data=cross.read_json(items["summary.json"])
    require(set(data)==local.SUMMARY_FIELDS and data["resultZip"]==name and data["stage"]==stage,
            "Wrong diagnostic identity")
    allowed=required|{"active.mat"}|{job+".mat" for job in ref.names(stage)}
    for record in data["probes"]:
        if record:
            require(record["name"]+".mat" in items,"Missing diagnostic checkpoint")
    if stage=="S1":
        allowed.add("probe.png")
    require(all(k in allowed or re.fullmatch(r"diagnostics_\d{8}_\d{6}_\d{3}\.txt",k) for k in items),
            "Unexpected diagnostic content")
    return raw


def failure_bundle(record,root,work,zip_items):
    """Attachment failure must not change or replace the original verdict."""
    def encode(data):
        return json.dumps(data,ensure_ascii=True,allow_nan=False,sort_keys=True).encode("ascii")

    if record["stage"] and record["step"] in ("smoke","finish"):
        try:
            raw=result_archive(root,work,record["stage"])
            info=dict(record,result_zip="result.zip",resultSha256=local.sha(raw))
            return zip_items({"failure.json":encode(info),"result.zip":raw})
        except Exception:
            # Keep the primary error even when the candidate is missing, corrupt or over budget.
            pass
    return zip_items({"failure.json":encode(record)})
