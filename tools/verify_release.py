"""Offline walkthrough, package-help and evidence controls for a source-only checkout."""
import base64
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import re
import struct
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zlib

import package_t1 as pkg
import reference_release as ref
import release_report as media
import release_sources
from freeze_p1 import read_json, require


SHOTS = {
    "warehouse": (1920,1080,"6dd35d3b6eb394bc8b05dd29ed91f08c866ebf2a41ac37918ca8cb0b82d1f495"),
    "cell": (1600,1200,"cc95820ee12609e27b3a0ed95bc42d67261611a1ec27dbdd2c8a392a507572a5"),
}
EXAMPLES = {"examples/demo_"+n+".m" for n in ref.NAMES} | {"examples/rap_help.m"}
FILMS = {"tools/"+n+".m" for n in ("compare_release","film_walkthrough","film_demo_floor","film_demo_cell")}


def embedded(raw, name):
    """The exact two inspected synthetic renders must remain passive and self-contained."""
    w,h,expected = SHOTS[name]
    require(len(raw)<131072 and raw.isascii() and b"<!" not in raw and b"<?" not in raw,"Document encoding")
    view = ET.fromstring(raw)
    ns = "{http://www.w3.org/2000/svg}"
    link = "{http://www.w3.org/1999/xlink}href"
    require([e.tag for e in view.iter()]==[ns+n for n in ("svg","title","desc","image")],"Embedded markup")
    require(view.attrib==dict(role="img",viewBox=f"0 0 {w} {h}") and not view[0].attrib and not view[1].attrib
            and view[0].text=="Synthetic "+name and view[1].text.startswith("Synthetic "),"Image labels")
    image = view[2]
    value = image.get(link,"")
    require(value.startswith("data:image/png;base64,") and
            image.attrib=={"width":str(w),"height":str(h),link:value},"Asset reference")
    blob = base64.b64decode(value.split(",",1)[1],validate=True)
    require(blob[:8]==b"\x89PNG\r\n\x1a\n","Embedded PNG")
    pos = 8
    blocks = []
    for tag in [b"IHDR",b"PLTE",b"pHYs",b"IDAT",b"IEND"]:
        size,key = media.unpack(blob,pos,len(blob),"I4s")
        raw_chunk = blob[pos+8:pos+8+size]
        crc, = media.unpack(blob,pos+8+size,len(blob),"I")
        require(key==tag and zlib.crc32(tag+raw_chunk)==crc,"Embedded chunk")
        blocks.append(raw_chunk)
        pos += 12+size
    require(len(blob)==pos and not blocks[-1] and len(blocks[1])==768 and
            blocks[0]==struct.pack(">IIBBBBB",w,h,8,3,0,0,0),"Image layout")
    require(sha256(raw).hexdigest()==expected,"Reviewed image differs")
    data = zlib.decompress(blocks[3])
    require(len(data)==(w+1)*h and not any(data[::w+1]) and len(set(data))>32,"Image raster")
    return len(blob)


def atom(key, payload):
    return struct.pack(">I4s",len(payload)+8,key)+payload


def ints(*values):
    return struct.pack(">"+"I"*len(values),*values)


def sample(n=2,offset=1000):
    """Inert length-prefixed units exercise only the sample-table reader."""
    payload = ints(1)+b"\x65"+(ints(1)+b"\x41")*(n-1)
    header = atom(b"ftyp",b"isom")
    pos = len(header)+16
    entry = bytes(24)+struct.pack(">HH",1920,1080)+bytes(50)+atom(b"avcC",b"X")
    pieces = [(b"stsd",ints(0,1)+atom(b"avc1",entry)),(b"stts",ints(0,1,n,1000)),
              (b"ctts",ints(0,1,n,offset)),(b"stsz",ints(0,0,n)+ints(5)*n),(b"stco",ints(0,1,pos)),
              (b"stsc",ints(0,1,1,n,1))]
    table = b"".join(atom(name,body) for name,body in pieces)
    mdia = (atom(b"mdhd",ints(0,0,0,30000,1000*n))+atom(b"hdlr",ints(0,0)+b"vide")
            +atom(b"minf",atom(b"stbl",table)))
    return header+atom(b"mdat",bytes(8)+payload)+atom(b"moov",atom(b"trak",atom(b"mdia",mdia)))


class ReleaseChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo,cls.full = [read_json(pkg.read_member("tests/fixtures/walkthrough"+suffix+".json"))
                             for suffix in ("","_b20")]

    def test_walkthrough_rebuilt(self):
        for name,data in (("walkthrough",ref.examples()),("walkthrough_b20",ref.overview())):
            self.assertEqual(ref.stable(data),pkg.read_member(f"tests/fixtures/{name}.json"))
        ref.validate(self.demo,self.full)

    def test_pallet_evidence(self):
        cases = [("rows",1,[0,0,241,660,580,190,3],"geometry"),
                 ("lifts",0,1,"upper carton"),("lifts",1,2,"Obstructed"),
                 ("lifts",2,1,"restoration"),("actions",3,"Close","Return and close"),
                 ("probability",0,0,"probabilities"),("targets",2,[0]*6,"Restore to pallet")]
        for field,index,value,why in cases:
            d = deepcopy(self.demo)
            d["pallet"][field][index] = value
            with self.subTest(field=field,index=index),self.assertRaisesRegex(ValueError,why):
                ref.validate(d,self.full)
        for area,key,why in (("pallet","erc","Expected rehandles"),("cell","samples","timing")):
            d = deepcopy(self.demo)
            d[area][key] = 0
            with self.assertRaisesRegex(ValueError,why):
                ref.validate(d,self.full)

    def test_paired_clock_evidence(self):
        cases = [
            (("twoway","supply"),"fixed","identity"),
            (("fixed","outages",0,"lengthS"),70,"Different floor input"),
            (("fixed","reference","choices"),[],"Different recall"),
            (("twoway","reference","bargains"),[],"Negotiation"),
            (("fixed","reference","report","orders",1,"shipped"),3,"Carton count"),
            (("fixed","reference","report","orders",1,"closedS"),998,"Last placement"),
            (("fixed","reference","report","orders",1,"shippedS"),1799,"Departure clock"),
            (("fixed","reference","requests",0,"state"),"Pending","Unserved"),
            (("fixed","reference","requests",0,"endedS"),220,"Target return"),
            (("fixed","reference","requests",0,"boxId"),"O01-001","Target at request"),
            (("fixed","reference","requests",0,"timeS"),145,"overlap"),
            (("fixed","reference","events",1),self.demo["fixed"]["reference"]["events"][0],"Event order"),
        ]
        for path,bad,why in cases:
            d = deepcopy(self.demo)
            row = d
            for key in path[:-1]:
                row = row[key]
            row[path[-1]] = bad
            with self.subTest(at=path),self.assertRaisesRegex(ValueError,why):
                ref.validate(d,self.full)

    def test_b20_incidents(self):
        for label,why in (("|CartGo|","scene"),("|Collect|","cart timeline")):
            d = deepcopy(self.full)
            events = d["reference"]["events"]
            events.pop(next(i for i,v in enumerate(events) if label in v))
            with self.assertRaisesRegex(ValueError,why):
                ref.validate(self.demo,d)
        d = deepcopy(self.full)
        d["reference"]["side"]["log"][6][0]+=1
        with self.assertRaisesRegex(ValueError,"Committed delivery"):
            ref.validate(self.demo,d)

    def test_film_schedules(self):
        self.assertEqual(ref.film_time("aisle",225),(108.5,3))
        self.assertEqual(ref.film_time("cart",300),(212,6))
        self.assertEqual(ref.film_time("overview",3599),(3600,27))
        for label,frame,second in (("overview",1085,213),("aisle",582,187)):
            expected,_ = ref.film_time(label,frame)
            self.assertEqual(expected,second)
            ref.check_time(second,expected)
            for changed in (second-2**-45,second+2**-45):
                with self.assertRaisesRegex(ValueError,"Presentation tick"):
                    ref.check_time(changed,expected)
        for key in ("cart","aisle","overview"):
            n = media.FRAMES[key]
            for k in (-1,.5,n,True):
                with self.assertRaisesRegex(ValueError,"Frame range"):
                    ref.film_time(key,k)
            values = [float(ref.film_time(key,i)[0]) for i in range(n)]
            ref.frames(key,values)
            values[-31] = values[-1]
            with self.assertRaisesRegex(ValueError,"Presentation time"):
                ref.frames(key,values)
            with self.assertRaisesRegex(ValueError,"Frame count"):
                ref.frames(key,values[:-1])

    def test_aisle_replay(self):
        side = self.full["reference"]["side"]
        self.assertEqual([ref.custody(side,x)[9] for x in (98,99,129,147,148,178,213)],[0,1,1,1,0,1,0])
        self.assertEqual([ref.custody(side,x)[10] for x in (128,129,148,212,213)],[0,1,1,1,0])
        self.assertEqual(ref.custody(side,213)[7],1)
        times = list(range(side["endS"]+1))
        values = [ref.custody(side,t) for t in times]
        x = dict(zip(("load","asks","outside","shipped"),[list(r) for r in list(zip(*values))[9:]],strict=True))
        x.update(seconds=times,reported=[r[:9] for r in values],different=[j for j,v in enumerate(values) if v[9]])
        self.assertEqual(ref.check_ticks(x,side),265)
        x["reported"][99][8]+=1
        with self.assertRaisesRegex(ValueError,"Aisle custody at 99"):
            ref.check_ticks(x,side)
        track = [[0,2,0,0,12,12,1,1,1,4],[2,3,6,6,8,8,1,2,1,1]]
        self.assertEqual([ref.center(track,t) for t in (0,1,2,2.5,3)],[0,2,6,7.5,8])
        track[1][3]+=1
        with self.assertRaisesRegex(ValueError,"continuity"):
            ref.center(track,3)

    def test_real_transfer_reference(self):
        n,turns,on,off = ref.transfers()
        self.assertEqual((n,turns),(16966,[-180,-180,180]))
        self.assertEqual([round(k*500) for k in on+off],[1688,8512,12464,5669,10537,15400])
        end,pickup,drop = ref.rack_transfer()
        self.assertAlmostEqual(end,59.62409096576978,places=9)
        self.assertTrue(0<pickup[0]<drop[0]<pickup[1]<drop[1]<end)

    def test_writer_profile(self):
        data = sample()
        self.assertAlmostEqual(media.inspect(data,2),2/30)
        self.assertAlmostEqual(media.inspect(sample(1000),1000),1000/30)
        with self.assertRaisesRegex(ValueError,"Composition times"):
            media.inspect(sample(1000,1001),1000)
        for a,b,why in [(b"vide",b"soun","Video track"),(b"avc1",b"abcd","H.264"),
                         (struct.pack(">HH",1920,1080),struct.pack(">HH",900,1080),"dimensions"),
                         (ints(30000,2000),ints(29999,2000),"duration"),
                         (b"stts"+ints(0,1,2,1000),b"stts"+ints(0,1,2,1010),"Decode intervals"),
                         (b"ctts"+ints(0,1,2,1000),b"ctts"+ints(0,1,2,998),"Composition times"),
                         (ints(5,5),ints(5,4),"Payload length"),(ints(1)+b"\x65",ints(1)+b"\x09","coded slice")]:
            self.assertEqual(data.count(a),1)
            with self.subTest(rule=why),self.assertRaisesRegex(ValueError,why):
                media.inspect(data.replace(a,b),2)
        with self.assertRaisesRegex(ValueError,"Truncated"):
            media.inspect(data[:-1],2)
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            media.atoms(data+data)

    def test_decoder_receipt(self):
        info = dict(width=1920,height=1080,fps=30,frames=720,bytes=2200,renderSeconds=3,elapsedSeconds=5,
                    startedJST="20261229-060000-000",endedJST="20261229-060005-000")
        media.decode_receipt(info,2200,720)
        for k,v,why in (("fps",29,"Decoder"),("frames",719,"Decoder"),("bytes",2201,"Decoder"),
                        ("renderSeconds",6,"Render clock"),("endedJST","20261229-060003-000","JST")):
            with self.subTest(key=k),self.assertRaisesRegex(ValueError,why):
                media.decode_receipt(dict(info,**{k:v}),2200,720)

    def test_synthetic_previews(self):
        for name,size in (("warehouse",42271),("cell",32372)):
            path = "docs/media/"+name+".svg"
            self.assertIn(path,pkg.FILES)
            raw = pkg.read_member(path)
            self.assertEqual(embedded(raw,name),size)
            for old,new,why in [(b'<image ',b'<script/><image ',"markup"),
                                (b"xlink:href=",b'onload="bad" xlink:href=',"reference"),
                                (b"data:image/png",b"missing.png","reference"),
                                (b"</desc>",b" altered</desc>","differs")]:
                with self.assertRaisesRegex(ValueError,why):
                    embedded(raw.replace(old,new),name)

    def test_documentation_and_paths(self):
        readme = pkg.read_member("README.md").decode()
        for name in SHOTS:
            self.assertIn("docs/media/"+name+".svg",readme)
        for name in ref.NAMES:
            self.assertIn("demo_"+name,readme)
        paths = [p for p in pkg.FILES if p.startswith("resources/")]
        self.assertEqual(len(paths),41)
        refs = []
        for name in ["gsc2026.prj",*paths]:
            raw = pkg.read_member(name)
            self.assertTrue(raw.isascii() and b"<!" not in raw)
            self.assertNotRegex(raw,rb"\.\.[/\\]|[A-Z]:[\\/]|(?i:startupfile|shutdownfile)")
            for item in ET.fromstring(raw).iter():
                if "Ref" in item.attrib:
                    self.assertEqual(item.get("Type"),"Relative")
                    refs.append(item.get("Ref"))
        self.assertCountEqual(refs,["src","examples","tools"])

    def test_activation_boundary(self):
        self.assertEqual(set(pkg.EXAMPLE_FILES),EXAMPLES)
        self.assertTrue(EXAMPLES | FILMS <= set(pkg.FILES))
        self.assertTrue(FILMS<=set(pkg.MODEL_TOOLS))
        specs = pkg.load_manifest()["stages"]
        self.assertTrue(EXAMPLES<=set(specs["S1"]["files"]))
        for name,data in specs.items():
            self.assertTrue(FILMS.isdisjoint(data["files"]))
            if name!="S1":
                self.assertTrue(EXAMPLES.isdisjoint(data["files"]))
        self.assertFalse(any(p.startswith("docs/history/review_v") for p in pkg.FILES))
        for p in EXAMPLES:
            self.assertNotRegex(pkg.read_member(p),rb"(?i)webread|data[/\\]raw|finalOrders|tuningOrders|gateOrders")
        cell = pkg.read_member("examples/demo_cell.m").decode()
        self.assertEqual(cell.count("open(model);"),1)
        self.assertIn('if nargout==0 && usejava(\'desktop\')',cell)
        self.assertIn('model = rap.buildCell(char(folder));',cell)
        self.assertIn('string(model)==fullfile(folder,"pallet_cell.slx") && isfile(model)',cell)
        self.assertNotIn("open_system(",cell)
        for bad in ("examples/extra.m","examples/nested/demo_cell.m","extra/demo_pallet.m"):
            with patch.object(pkg,"FILES",pkg.FILES+(bad,)):
                self.assertIn("C1: file location not allowed: "+bad,pkg.source_layout_errors())

    def test_help_for_every_source(self):
        sections = {}
        for page in ("ab","cd","efgh","ijklmnop","qrs","tuvwxyz"):
            text = pkg.read_member("docs/api/"+page+".md").decode("ascii")
            for part in text.split("## rap.")[1:]:
                key,body = part.split("\n",1)
                self.assertIn(key[0].lower(),page)
                self.assertNotIn(key,sections)
                sections[key] = body
        sources = {Path(k).stem:k for k in pkg.FILES if k.startswith("src/+rap/") and k.endswith(".m")}
        self.assertEqual(set(sections),set(sources))
        enriched = 0
        for name,path in sources.items():
            body = sections[name]
            raw = pkg.read_member(path).decode("utf-8")
            decl = raw.splitlines()[0]
            if decl.startswith("classdef"):
                decl = next(s.strip() for s in raw.splitlines() if " = "+name+"(" in s)
            self.assertIn(decl.removeprefix("function "),body)
            self.assertTrue(raw.splitlines()[1].strip().startswith("%"))
            for bit in ("Inputs","Outputs","Units","Errors"):
                self.assertEqual(body.count("**"+bit+"**"),1)
            enriched += "Inputs - " in raw
            for label in set(re.findall(r"""["']((?:rap|test|demo|film):[\w:]+)["']""",raw)):
                self.assertIn(label,body)
        self.assertGreaterEqual(enriched,67)

    def test_prior_replays_protected(self):
        for path in release_sources.DIGESTS:
            raw = pkg.read_member(path)
            prior = release_sources.previous(path,raw)
            self.assertNotEqual(prior,raw)
            for altered in (raw[:-1],raw+b"\n",raw.replace(b"end",b"xxx",1),prior):
                with self.assertRaisesRegex(ValueError,"Changed release"):
                    release_sources.previous(path,altered)
