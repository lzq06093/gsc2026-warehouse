"""Check local v52 source shots against their clocks, measurements and decoded receipts."""
import argparse
from datetime import datetime
from hashlib import sha256
from itertools import accumulate
import math
from pathlib import Path
import struct

from freeze_p1 import read_json, require
import reference_release as ref

ROOT = Path(__file__).resolve().parents[1]
FRAMES = dict(overview=3600, cell=720, rack=895, timing=900, aisle=720, cart=720)
TIMING = "d57790875da8d9cc24f9fa69457b739d1c4865e235b453ef9e1a049465a4f6b6"


def atoms(data, start=0, end=None):
    """Positions in a local MATLAB MPEG-4 file. Reject unknown size encodings."""
    end = len(data) if end is None else end
    found = {}
    while start<end:
        require(8<=end-start,"Truncated box header")
        n,tag = struct.unpack_from(">I4s",data,start)
        require(8<=n<=end-start,"Truncated box")
        require(tag not in found,"Duplicate box or second track")
        found[tag] = (start+8,start+n)
        start += n
    return found


def unpack(data, start, end, layout):
    require(start>=0 and start+struct.calcsize(">"+layout)<=end<=len(data),"Short video table")
    return struct.unpack_from(">"+layout,data,start)


def table(data, span, n):
    a,b = span
    version,count = unpack(data,a,b,"II")
    require(version==0 and 0<count<=n and b-a==8+8*count,"Timing table size")
    entries = []
    for start in range(a+8,b,8):
        run,value = unpack(data,start,b,"II")
        require(0<run<=n-len(entries),"Timing run length")
        entries.extend([value]*run)
    require(len(entries)==n,"Timing sample count")
    return entries


def inspect(data, n):
    """Check the writer profile, presentation times, access units and track count."""
    top = atoms(data)
    require({b"ftyp",b"mdat",b"moov"}<=top.keys(),"Missing movie data")
    movie = atoms(data,*top[b"moov"])
    track = atoms(data,*movie[b"trak"])
    media = atoms(data,*track[b"mdia"])
    a,b = media[b"hdlr"]
    require(unpack(data,a+8,b,"4s")==(b"vide",),"Video track required")
    a,b = media[b"mdhd"]
    version,_,_,scale,dur = unpack(data,a,b,"IIIII")
    require(version==0 and scale==30000 and abs(dur-1000*n)<=1+n//1000,"Unexpected duration")
    info = atoms(data,*media[b"minf"])
    records = atoms(data,*info[b"stbl"])
    a,b = records[b"stsd"]
    require(unpack(data,a,b,"II")==(0,1),"AVC sample description")
    entries = atoms(data,a+8,b)
    require(list(entries)==[b"avc1"],"Expected H.264")
    a,b = entries[b"avc1"]
    require(unpack(data,a+24,b,"HH")==(1920,1080),"Video dimensions")
    require(b"avcC" in atoms(data,a+78,b),"AVC parameters")
    durations = table(data,records[b"stts"],n)
    offsets = table(data,records[b"ctts"],n)
    require(abs(sum(durations)-dur)<=1 and all(abs(x-1000)<=1 for x in durations),"Decode intervals")
    stamps = sorted(t+d for t,d in zip(accumulate(durations[:-1],initial=0),offsets,strict=True))
    require(stamps[0]==1000 and all(abs(t-(i+1)*1000)<=n//1000 for i,t in enumerate(stamps)) and
            all(999<=y-x<=1001 for x,y in zip(stamps,stamps[1:])),"Composition times")
    a,b = records[b"stsz"]
    require(unpack(data,a,b,"III")==(0,0,n) and b-a==12+4*n,"Sample count")
    lengths = unpack(data,a+12,b,f"{n}I")
    a,b = records[b"stco"]
    flag,chunks,offset = unpack(data,a,b,"III")
    begin,end = top[b"mdat"]
    require(flag==0 and chunks==1 and b-a==12 and offset==begin+8 and offset+sum(lengths)==end,
            "Payload length")
    a,b = records[b"stsc"]
    require(b-a==20 and unpack(data,a,b,"IIIII")==(0,1,1,n,1),"Unexpected chunk map")
    for size in lengths:
        finish = offset+size
        has_slice = False
        while offset<finish:
            length,tag = unpack(data,offset,finish,"IB")
            require(0<length<=finish-offset-4 and tag<128,"Damaged video unit")
            has_slice |= (tag&31) in (1,5)
            offset += 4+length
        require(has_slice and offset==finish,"Missing coded slice")
    return dur/scale


def decode_receipt(report, size, n):
    require((report["width"],report["height"],report["fps"],report["frames"],report["bytes"])==
            (1920,1080,30,n,size),"Decoder evidence")
    elapsed = report["elapsedSeconds"]
    require(0<=report["renderSeconds"]<=elapsed and math.isfinite(elapsed),"Render clock")
    begin,end = (datetime.strptime(report[key],"%Y%m%d-%H%M%S-%f") for key in ("startedJST","endedJST"))
    require(end>=begin and abs((end-begin).total_seconds()-elapsed)<1,"JST receipt")


def read_trace(d,shot,replay):
    n = FRAMES[shot]
    trace = read_json((d/"timeline.json").read_bytes())
    require(trace["name"]==shot and trace["preview"] is False and trace["frames"]==n and
            abs(trace["seconds"]-n/30)<1e-9,"Shot metadata")
    ref.show_clock(shot,trace["modelS"],trace["details"],replay)
    samples = trace["samples"]
    require(len(samples)>=9 and all(type(j) is int for j in samples) and
            samples==sorted(set(samples)) and samples[0]==1 and samples[-1]==n,"Keyframe roster")
    for k in samples:
        png = (d/f"sample_{k:04d}.png").read_bytes()
        require(png.startswith(b"\x89PNG\r\n\x1a\n") and unpack(png,16,len(png),"II")==(1920,1080),
                "Keyframe dimensions")
    return len(samples)


def compare(folder, projection):
    replay = ref.overview()["reference"]
    ticks = ref.check_ticks(read_json(projection.read_bytes()),replay["side"])
    print("Aisle seconds",replay["side"]["endS"]+1,"vehicle occupancy differences vs old overlay",ticks)
    marks = total = 0
    lines = []
    for shot,n in FRAMES.items():
        d = folder/shot
        path = d/(shot+".mp4")
        data = path.read_bytes()
        digest = sha256(data).hexdigest()
        lines.append(digest+"  "+shot+"/"+path.name)
        duration = inspect(data,n)
        decode_receipt(read_json(path.with_suffix(".mp4.json").read_bytes()),len(data),n)
        if shot=="timing":
            require(digest==TIMING,"Earlier execution replay")
        else:
            marks += read_trace(d,shot,replay)
        total += len(data)
        print(shot,n,"frames",f"{duration:.7f}","s",len(data),"bytes",digest)
    require((folder/"SHA256SUMS.txt").read_text(encoding="ascii").splitlines()==lines,"Local film inventory")
    print("H.264 only, 1920 x 1080, 30 fps nominal.",sum(FRAMES.values()),"frames",marks,
          "source samples",total,"bytes. Decoder receipts and local inventory match.")


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--compare",action="store_true",required=True)
    cli.add_argument("--folder",type=Path,default=ROOT/"out"/"video")
    cli.add_argument("--projection",type=Path,default=ROOT/"out"/"autopilot"/"aisle52.json")
    args = cli.parse_args()
    compare(args.folder,args.projection)
