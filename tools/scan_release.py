"""Read-only release risk inventory. Findings never include matched text or identity strings."""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
from getpass import getuser
import hashlib
import io
import json
from pathlib import Path
import re

from ci_inputs import ROOT,git,fresh
from freeze_p1 import require
import run_local as local

# Exact root paths and reviewed bytes only. All unrelated risk checks still run.
KNOWN_LICENSES = {
    "LICENSE":"1588d828ae112aa19133d10a6c62d89c86ec763c43976c7319c3bf39429f1501",
    "THIRD_PARTY_NOTICES.md":"b1dd2456576077159a3dde8f0f50ab22a9fa8587478d4bc8609299f5d6fd1cd5",
}
BIG = 5_000_000
MAX_SCAN = 24*1024*1024
MAIL=re.compile(rb"(?<![a-zA-Z0-9._+-])[a-zA-Z0-9._%+-]+@(?:[a-zA-Z0-9-]+[.])+[a-zA-Z]{2,63}(?![a-zA-Z0-9.-])")
RULES = {
    "drive_path":rb"(?i)(?<![a-z0-9])d:[\\/]+",
    "profile_path":rb"(?i)(?<![a-z0-9])c:[\\/]+users[\\/]+",
    "profile_posix":rb"(?i)(?:/home/|/users/)[a-z0-9_.-]+/",
    "token":rb"(?i)(?:\bgh[pousr]_[a-z0-9]{25,}|\bgithub_pat_[a-z0-9_]{32,}|\bsk-(?:proj-)?[a-z0-9_-]{20,}"
            rb"|\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|\bxox[baprs]-[a-z0-9-]{20,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
            rb"|\beyJ[a-z0-9_-]{10,}\.[a-z0-9_-]{10,}\.[a-z0-9_-]{10,}"
            rb"|\b(?:api[_-]?key|password|secret|access[_-]?token)\b\s*[:=]\s*[\x22'][a-z0-9-_.+/=]{16,}[\x22'])",
    "credit_or_license":rb"(?i)\b(?:copyright(?:\s+\(c\))?\s+[0-9]{4}|spdx-license-identifier\s*:|"
                        rb"adapted\s+from|copied\s+from|redistribution\s+and\s+use|permission\s+is\s+hereby\s+granted|third.party\s+code)\b",
    "large_file_pointer":rb"(?m)^version https://git-lfs[.]github[.]com/spec/v1$",
    "raw_order_object":rb'''["'][0-9]{8}["']\s*:\s*\{[^{}]{0,600}["']item_sequence["']\s*:\s*\{''',
    "raw_carton_object":rb'''["']article["']\s*:\s*["'][^"'\n]{1,120}["'][^{}]{0,1200}["']weight/kg["']\s*:\s*\d'''}
PATTERNS={k:re.compile(v) for k,v in RULES.items()}
CODE={".py",".m",".sh",".c",".cc",".cpp",".h",".jl",".ts",".js",".ps1",".java"}


def noreply(addr):
    return addr.lower().endswith((b"@users.noreply.github.com",b"@noreply.github.com"))


def signatures(raw,user):
    result=Counter()
    for m in MAIL.finditer(raw):
        result["noreply_address" if noreply(m[0]) else "other_email"]+=1
    if user and len(user)>=3 and user.lower() not in (b"user",b"root",b"runner"):
        result["local_username"]=len(re.findall(rb"(?i)(?<![a-z0-9])"+re.escape(user)+rb"(?![a-z0-9])",raw))
    for k,rule in PATTERNS.items():
        if rule.search(raw):
            result[k]=sum(1 for _ in rule.finditer(raw))
    # Structured source fragments sometimes list the weight first.
    if b"item_sequence" in raw and b"weight/kg" in raw and b"sequence" in raw:
        for section in re.finditer(rb'''["']item_sequence["']\s*:\s*\{''',raw):
            window=raw[section.start():section.end()+3000]
            if b"weight/kg" in window and b"article" in window and b"sequence" in window:
                result["possible_raw_excerpt"]+=1
    return +result


def known_license(label,data):
    return label in KNOWN_LICENSES and hashlib.sha256(data).hexdigest()==KNOWN_LICENSES[label]


def blob_name(labels):
    # An identical blob used at a different path still needs provenance review.
    return min(labels,key=lambda name:(name in KNOWN_LICENSES,name))


def contents_flags(data,label,user):
    flags=signatures(data,user)
    if known_license(label,data):
        flags.pop("credit_or_license",None)
    if Path(label).suffix.lower() in CODE:
        credits=re.findall(rb"(?im)^\s*[#%/]+[^\n]{0,160}?(?:https?://|(?:translated|ported|derived|adapted|copied)\s+from\s+|from Universal Robots)",data)
        if credits:
            flags["code_provenance_review"]+=len(credits)
    return flags


def category(path,length,mode="100644"):
    lower=path.lower()
    result=Counter()
    if length>BIG:
        result["over_5_MB"]+=1
    if length==local.DATA_BYTES or lower.endswith("/"+local.DATA_NAME) or lower==local.DATA_NAME or lower.startswith("data/raw/"):
        result["raw_file"]+=1
    if any(segment in lower.split("/") for segment in ("third-party","third_party","vendor","vendored","external","node_modules")):
        result["vendor_path"]+=1
    if mode not in ("100644","100755"):
        result["link_or_submodule"]+=1
    if lower.startswith((".team/",".git/","out/","dist/","inbox/","data/")) or lower=="agents.md":
        result["excluded_path"]+=1
    if length>MAX_SCAN:
        result["oversize_unread"]+=1
    if (Path(lower).suffix in (".zip",".mat",".slx",".bin",".gz",".dll",".exe",".tar",".7z",".jar",".pdf")
            or lower.endswith(".so")):
        result["opaque_content"]+=1
    return result


def safe_name(name,user):
    raw=name.encode("utf8","replace")
    if signatures(raw,user) or not re.fullmatch(r"[A-Za-z0-9._+/ -]{1,180}",name):
        return "masked-path-"+hashlib.sha256(raw).hexdigest()[:12]
    return name


def identity_counts(records):
    people=set()
    addresses=set()
    mail_commits=mail_author=mail_committer=0
    author=committer=both=no_user=0
    unmasked=[]
    for sha,person,recorder in records:
        a,b=not noreply(person),not noreply(recorder)
        author+=a
        committer+=b
        both+=a and b
        no_user+=not a and not b
        first=a and MAIL.fullmatch(person) is not None
        second=b and MAIL.fullmatch(recorder) is not None
        mail_author+=first
        mail_committer+=second
        mail_commits+=first or second
        if first:addresses.add(person.lower())
        if second:addresses.add(recorder.lower())
        if a:people.add(person.lower())
        if b:people.add(recorder.lower())
        if a or b:unmasked.append(sha)
    return dict(commits=len(records),otherAuthor=author,otherCommitter=committer,
                bothOther=both,affectedCommits=len(unmasked),identityFields=author+committer,
                uniqueOtherIdentities=len(people),noreplyOnlyCommits=no_user,
                uniqueNonNoreplyEmails=len(addresses),commitsWithEmail=mail_commits,
                authorEmailFields=mail_author,committerEmailFields=mail_committer,
                otherNonDomainFields=author+committer-mail_author-mail_committer,
                affectedIds=unmasked)


def chunks(objects):
    block=[]
    total=0
    for oid,size in objects:
        if block and (total+size>8_000_000 or len(block)>=512):
            yield block
            block=[]
            total=0
        block.append((oid,size))
        total+=size
    if block:
        yield block


def contents(objects):
    for block in chunks(objects):
        stream=io.BytesIO(git("cat-file","--batch",data=b"".join(k+b"\n" for k,_ in block)))
        for oid,n in block:
            head=stream.readline().split()
            require(head==[oid,b"blob",str(n).encode("ascii")],"Missing historical blob")
            data=stream.read(n)
            require(len(data)==n and stream.read(1)==b"\n","Truncated Git output")
            yield oid,data
        require(not stream.read(1),"Unexpected history content")


def history():
    refs=set(git("rev-list","--all").splitlines())
    all_ids=set(git("rev-list","--all","--reflog").splitlines())
    require(refs and refs<=all_ids,"No reachable commit history")
    rows=[]
    trees={}
    notes=[]
    for start in range(0,len(all_ids),128):
        cmd=sorted(all_ids)[start:start+128]
        stream=io.BytesIO(git("cat-file","--batch",data=b"".join(k+b"\n" for k in cmd)))
        for key in cmd:
            header=stream.readline().split()
            require(header[:2]==[key,b"commit"] and 0<int(header[2])<=MAX_SCAN,"Unexpected commit")
            body=stream.read(int(header[2]))
            require(stream.read(1)==b"\n","Commit framing")
            block,description=body.split(b"\n\n",1)
            tree=re.search(rb"(?m)^tree ([0-9a-f]+)$",block)[1]
            author=re.search(rb"(?m)^author [^\n]* <([^>\n]*)> ",block)
            committer=re.search(rb"(?m)^committer [^\n]* <([^>\n]*)> ",block)
            require(author is not None and committer is not None,"Malformed identity")
            sha=key.decode("ascii")
            rows.append((sha,author[1],committer[1]))
            trees.setdefault(tree,sha)
            notes.append((sha,description))
    return refs,rows,trees,notes


def findings():
    user=getuser().encode("utf8")
    before=git("rev-parse","HEAD").strip().decode("ascii")
    reachable,rows,trees,notes=history()
    registry=defaultdict(set)
    examples=defaultdict(list)
    totals=defaultdict(Counter)
    classified=set()
    unexamined=set()
    sizes={}
    maximum=0
    checkout_maximum=0
    def append(group,raw,loc,blob):
        if raw:
            totals[group].update(raw)
            if len(examples[group])<120:
                examples[group].append(dict(path=safe_name(loc,user),object=blob,counts=dict(raw)))
    for key,note in notes:
        append("messages",signatures(note,user),"commit-message",key)
    for line in git("for-each-ref","--format=%(objectname) %(objecttype)").splitlines():
        oid,kind=line.split()
        if kind==b"tag":
            body=git("cat-file","tag",oid.decode("ascii"))
            append("tags",signatures(body,user),"annotated-tag",oid.decode("ascii"))
    for tree in sorted(trees):
        for line in git("ls-tree","-rlz",tree.decode("ascii")).split(b"\0"):
            if not line:continue
            header,path=line.split(b"\t",1)
            mode,kind,oid,size=header.split()
            label=path.decode("utf8","replace")
            n=int(size) if size!=b"-" else 0
            if (label,mode,oid) in classified:continue
            classified.add((label,mode,oid))
            flags=category(label,n,mode.decode("ascii"))
            append("historicalPaths",flags+signatures(path,user),label,oid.decode("ascii"))
            if kind!=b"blob" or flags["excluded_path"] or flags["raw_file"] or flags["oversize_unread"]:
                unexamined.add(oid)
                continue
            registry[oid].add(label)
            sizes[oid]=n
            maximum=max(maximum,n)
    analyzed=0
    for oid,data in contents(sorted((k,n) for k,n in sizes.items() if k not in unexamined)):
        analyzed+=1
        name=blob_name(registry[oid])
        flags=contents_flags(data,name,user)
        if b"\0" in data:flags["binary_review"]+=1
        append("historicalBlobs",flags,name,oid.decode("ascii"))
    files=sorted(set(git("ls-files","--cached","--others","--exclude-standard","-z").split(b"\0"))-{b""})
    active=0
    known=[]
    casefold={}
    for item in files:
        label=item.decode("utf8","strict")
        dest=ROOT/label
        flags=category(label,0)
        if flags["excluded_path"] or flags["raw_file"]:
            append("checkout",flags,label,"excluded")
            continue
        if not dest.is_file() or dest.resolve()!=dest:
            append("checkout",Counter(missing_or_redirected=1),label,"missing")
            continue
        size=dest.stat().st_size
        checkout_maximum=max(checkout_maximum,size)
        flags=category(label,size)+signatures(item,user)
        maximum=max(maximum,size)
        if label.casefold() in casefold:flags["case_collision"]+=1
        casefold[label.casefold()]=label
        if not flags["oversize_unread"] and not flags["raw_file"]:
            raw=dest.read_bytes()
            if known_license(label,raw):
                known.append(label)
            flags+=contents_flags(raw,label,user)
            if b"\0" in raw:flags["binary_review"]+=1
            if b"\r" in raw and b"\0" not in raw:flags["non_lf_text"]+=1
            if Path(label).suffix.lower() in CODE:active+=1
        append("checkout",flags,label,"checkout")
    require(before==git("rev-parse","HEAD").strip().decode("ascii"),"HEAD moved while scanning")
    gross=identity_counts(rows)
    gross["reachableCommits"]=len(reachable)
    gross["reflogOnlyCommits"]=len(rows)-len(reachable)
    gross["reachableAffected"]=sum(key.encode() in reachable for key in gross["affectedIds"])
    return dict(head=before,scope="Checkout plus every commit reachable from local refs and reflogs",
                identities=gross,trees=len(trees),uniqueBlobs=analyzed,unreadObjects=len(unexamined),
                checkoutPaths=len(files),codeFiles=active,maximumBytes=maximum,checkoutMaximumBytes=checkout_maximum,
                knownLicenses=known,totals=dict(totals),
                samples=dict(examples),limitPerSection=120,
                limitations="Paths and matching values are masked where sensitive. The scan cannot determine authorship, rights or absence of secrets.")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--report",type=Path,help="Optional new JSON report under out/")
    cli.add_argument("--compare",action="store_true",help="Check coverage and redaction without changing the checkout")
    args=cli.parse_args()
    r=findings()
    values={k:v for k,v in r.items() if k not in ("identities","samples")}
    values["identities"]={k:v for k,v in r["identities"].items() if k!="affectedIds"}
    if args.compare:
        require(set(r["knownLicenses"])==set(KNOWN_LICENSES),"Missing or changed reviewed license text")
        require(r["identities"]["commits"]==len(git("rev-list","--all","--reflog").splitlines()) and
                r["trees"]>0 and r["uniqueBlobs"]>0 and r["checkoutPaths"]>0,"Incomplete release scan")
    serialized=(json.dumps(r,indent=2,sort_keys=True)+"\n").encode("ascii")
    require(not MAIL.search(serialized) and not PATTERNS["token"].search(serialized),"Unmasked report")
    if args.report:
        target=args.report.absolute()
        require(ROOT/"out" in target.parents and target.suffix==".json" and not target.exists(),"Fresh local report only")
        fresh(target,serialized)
    print(json.dumps(values,sort_keys=True))
    print("Read-only inventory. Counts need manual review. No publication decision.")


if __name__=="__main__":
    main()
