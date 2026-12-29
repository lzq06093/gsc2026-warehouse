"""Offline checks of extended stress controls. No tuning data or MATLAB required."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import package_t1 as pkg
import reference_stress as audit
import stall_cases as baseline
import stall_panel
import stress_batch as batch
import stress_cases as s
import stress_report as report
import stress_witness as witness


def scratch():
    parent = pkg.ROOT/"out"
    if parent.resolve()!=parent:
        raise ValueError("Redirected test directory")
    parent.mkdir(exist_ok=True)
    return TemporaryDirectory(dir=parent,prefix="checks-stress-")


class StressChecks(unittest.TestCase):
    def test_design(self):
        audit.check_plan(s.design())
        for k in ("steps","sample","starts","draw","block"):
            d = s.design()
            d[k] -= 1
            with self.subTest(k=k),self.assertRaises(ValueError):
                audit.check_plan(d)
        self.assertEqual(s.SIZES,audit.NUMBERS)
        self.assertEqual(sum(s.SIZES.values()),202000)
        self.assertEqual(sum(len(list(batch.blocks(name))) for name in s.SIZES),1010)
        for name,budget in audit.NUMBERS.items():
            groups = list(batch.blocks(name))
            self.assertEqual([groups[0][0],groups[-1][0]],[[name,1,200],[name,budget-199,budget]])
        self.assertEqual(baseline.SEEDS["mixed"],202844000)
        self.assertEqual(baseline.BUDGET["large"],200)
        self.assertEqual(s.make("mixed",100000)["seed"],253100000)
        for i in (0,True,100001,1.0):
            with self.assertRaisesRegex(ValueError,"Case identity"):
                s.make("mixed",i)

    def test_prefix_guard(self):
        with scratch() as tmp:
            path = Path(tmp).resolve()/"prefix"
            with self.assertRaisesRegex(ValueError,"Staged pilot file"):
                s.decode_prefix(path)
            path.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError,"Pilot digest"):
                s.decode_prefix(path)
        with patch.object(s,"prefix",return_value={i:((240,180,110,2),) for i in range(1,51)}):
            self.assertEqual(s.make("large",2000)["ranks"],[46,47,48,49,50])
            self.assertEqual(s.make("large",1991)["ranks"],[1,2,3,4,5])
        with patch.object(s,"prefix",side_effect=AssertionError):
            self.assertEqual(audit.fixture(),s.FIXTURE.read_bytes())

    def test_new_cases(self):
        cases = json.loads(s.FIXTURE.read_bytes())["cases"]
        self.assertEqual([v["progress"]["quietS"] for v in cases],[0,60,0,17,0,60,53,0,17,0])
        self.assertEqual([len(v["reference"]["events"]) for v in cases],[80,88,54,18,95,141,162,82,18,72])
        self.assertEqual([v["progress"]["movingS"] for v in cases],[24,22,27,28,29,27,38,24,28,27])
        self.assertNotEqual(s.make("mixed",1),baseline.build("mixed",1))
        parent = s.make("opposed",3)
        change = baseline.mutate(parent,2)
        self.assertEqual(s.attempt(change,2)["blocked"],dict(episodes=1,maximumS=24))

    def test_strict_parent(self):
        a = s.attempt(s.make("opposed",3))
        rows = batch.walk_group(("opposed",3,a["score"],[],1,3))
        state = dict(id=("opposed",3),kept=[],score=a["score"])
        batch.track(state,rows,1,3)
        self.assertEqual(state["kept"],[])
        self.assertEqual([x["step"] for x in rows],[1,2,3])
        self.assertEqual(s.parent_steps([a,*rows]),{})
        for j,x in enumerate(rows,1):
            q = baseline.mutate(s.make("opposed",3),j)
            self.assertEqual(x,s.attempt(q,j))
        artificial = [dict(a,step=k,score=score) for k,score in enumerate([10,10,8,12,11,12,13])]
        self.assertEqual(s.parent_steps(artificial),{("opposed",3):[3,6]})
        stats = report.historical.stats([dict(a,score=v) for v in (0,1,3,9)])
        self.assertEqual((stats["medianS"],stats["p95S"]),(1,9))
        self.assertEqual(s.restored("opposed",3,[200]),baseline.mutate(s.make("opposed",3),200))
        for other in ([1,1],[5,3],[201],[0],[True]):
            with self.assertRaisesRegex(ValueError,"Accepted step"):
                s.restored("opposed",3,other)

    def test_interrupted_chain(self):
        row = s.make("recall",4)
        first = baseline.mutate(row,1)
        second = baseline.mutate(first,2)
        trial = s.attempt(second,2)
        kept = {("recall",4):[1,2]}
        self.assertEqual(s.restore_trial(trial,kept),second)
        with self.assertRaisesRegex(ValueError,"Selected input"):
            s.restore_trial(trial,{})
        start = dict(id=("recall",4),kept=[],score=0)
        entry = s.attempt(first,1)
        with self.assertRaisesRegex(ValueError,"Walk block"):
            batch.track(start,[entry],1,2)
        with self.assertRaisesRegex(ValueError,"Receipt identity"):
            batch.track(start,[trial],1,1)
        restored = batch.walk_group(("recall",4,entry["score"],[1],2,2))
        self.assertEqual(restored,[trial])

    def test_tie_order(self):
        inputs = [dict(family=name,index=i,step=j,score=gap,input=token)
                  for name,i,j,gap,token in [("low",1,0,10,"L"),("blocked",3,0,10,"C"),
                  ("blocked",2,2,10,"B"),("mixed",2,3,13,"M"),("blocked",2,0,10,"B")]]
        self.assertEqual([r["input"] for r in s.ordered(inputs)],["M","B","B","C","L"])
        self.assertEqual(audit.best_first(inputs,4),[(-13,"mixed",2,3),(-10,"blocked",2,0),
                                                     (-10,"blocked",3,0),(-10,"low",1,0)])
        with self.assertRaisesRegex(ValueError,"Identical input"):
            audit.best_first([*inputs,dict(inputs[0],score=11)],4)
        with self.assertRaisesRegex(ValueError,"Too few ranked"):
            s.choose(inputs)

    def test_roster(self):
        minimal = [{"family":k,"index":i,"step":0,"score":i,"input":k+str(i)}
                   for k,size in audit.NUMBERS.items() for i in range(1,size+1)]
        parents = [v for v in minimal if v["index"]>audit.NUMBERS[v["family"]]-20]
        changes = [dict(v,step=i) for v in parents for i in range(1,201)]
        for v in changes[:200]:
            v.update(score=100100,input="x"+str(v["step"]))
        panel = [*minimal,*changes]
        a = s.choose(panel)
        self.assertEqual(a,audit.panel(panel))
        self.assertEqual((a[0]["step"],a[199]["step"],a[200]["index"]),(1,200,41362))
        self.assertEqual([r["index"] for r in a[-5:-2]],[1562,229,570])
        with self.assertRaisesRegex(ValueError,"Attempt count"):
            audit.panel(panel[:-1])
        # Step two repeats step one. The highest remaining base is the first
        # shuffled draw. Skip that base exactly once in the control stratum.
        changes[1]["input"] = changes[0]["input"]
        minimal[41361]["score"] = 100099
        b = s.choose(panel)
        self.assertEqual(b,audit.panel(panel))
        self.assertEqual([x["step"] for x in b[:2]],[1,3])
        self.assertEqual((b[199]["index"],b[199]["step"],b[200]["index"]),(41362,0,17739))

    def test_blocks(self):
        case = s.make("mixed",1)
        item = s.attempt(case)
        key = ["mixed",1,1]
        with scratch() as temp:
            p = Path(temp).resolve()/"example"
            stamp = batch.now()
            data = dict(plan=batch.STAMP,key=key,started=stamp,ended=stamp,rows=[item])
            p.write_bytes(s.encode(dict(data=data,sha256=s.digest(data))))
            self.assertEqual(batch.load(p,key),audit.check_block(p,key))
            with self.assertRaisesRegex(ValueError,"Group identity"):
                audit.check_block(p,["mixed",1,200])
            with self.assertRaisesRegex(ValueError,"New local output"):
                batch.store(p,b"overwrite")
            data["rows"][0]["index"] = 999
            p.write_bytes(s.encode(dict(data=data,sha256="changed")))
            with self.assertRaisesRegex(ValueError,"Group checksum"):
                audit.check_block(p,key)
            with self.assertRaisesRegex(ValueError,"Block contents"):
                batch.load(p,key)
            data["ended"] = stamp[:-6]+"+08:00"
            p.write_bytes(s.encode(dict(data=data,sha256=s.digest(data))))
            with self.assertRaisesRegex(ValueError,"JST interval"):
                audit.check_block(p,key)

    def test_receipts(self):
        spec = s.make("recall",4)
        row = s.attempt(spec)
        audit.check_trial(row,spec,0)
        batch.partial_check(row,"recall",4,0)
        for field,x,reason in [("seed",1,"Wrong seed"),("step",3,"Wrong seed"),
                  ("input","other","ancestry"),("problem","limit","Unresolved outcome"),
                  ("motion",3600,"interval"),("score",3600,"interval"),
                  ("at",-1,"interval"),("digest","xx","Trace"),("jobs",-1,"Trace"),
                  ("checked",dict(row["checked"],ticks=0),"counts"),("violated",{"home":1},"premise"),
                  ("blocked",{"episodes":2},"premise")]:
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,reason):
                audit.check_trial(dict(row,**{field:x}),spec,0)
        for key in (dict(problem="limit"),dict(violated={"request":1})):
            with self.assertRaisesRegex(ValueError,"Inspect"):
                batch.partial_check(dict(row,**key),"recall",4,0)

    def test_trace(self):
        spec = s.make("recall",4)
        trial = s.attempt(spec)
        reference = dict(stall_panel.evidence(spec),number=1,step=0)
        report.check_input(reference,trial,{},1)
        for key,value,why in [("step",3,"Materialized"),("seed",0,"Materialized"),
                              ("number",2,"Materialized"),("slotCount",1,"Materialized")]:
            with self.assertRaisesRegex(ValueError,why):
                report.check_input(dict(reference,**{key:value}),trial,{},1)
        corrupted = deepcopy(reference)
        corrupted["reference"]["events"].pop()
        with self.assertRaisesRegex(ValueError,"Selected trace"):
            report.check_input(corrupted,trial,{},1)
        with self.assertRaisesRegex(ValueError,"Progress mismatch"):
            report.check_input(reference,dict(trial,motion=0),{},1)
        with self.assertRaisesRegex(ValueError,"Ancestry mismatch"):
            report.check_input(reference,dict(trial,input="test"),{},1)

    def test_minimal_controls(self):
        self.assertEqual(witness.verify_examples(),5)
        catalog = witness.witnesses()
        self.assertEqual([x["tried"] for x in catalog.values()],[22,21,37,21,31])
        self.assertEqual([x["deletions"] for x in catalog.values()],[10,13,13,14,14])
        terminals = [x["reduced"]["reference"]["requests"][0]["endedS"] for x in catalog.values()]
        self.assertEqual(terminals,[817,257,235,155,781])
        self.assertEqual(sum(x["before"]["problem"]=="limit" for x in catalog.values()),4)
        self.assertEqual(catalog[24559]["before"]["problem"],"IndexError")

    def test_cancelled_place(self):
        r = witness.witnesses()[9070]["reduced"]
        spec = witness.spec(r)
        good = r["reference"]
        self.assertEqual(witness.check_interruption(spec,good),"Sort")
        for field,find,old,new,why in [
                ("events","|RecallRequest|","|accepted","|other","Request witness"),
                ("events","|155|Scan|","|stack","|recall","Committed feed"),
                ("events","|167|RobotFailure|","|167|","|173|","No interrupted placement"),
                ("decks","|removed|","|removed|","|plan|","Missing suffix removal"),
                ("decks","|removed|","002,0,0","002,1,0","Built prefix"),
                ("decks","|removed|","002,0,0,0,0","002,0,0,0,0|O02-001,0,219,0,0","still planned"),
                ("events","|817|Sort|","|Sort|","|Place|","carton placed"),
                ("events","|817|Sort|","|Sort|","|Container|","Physical return count"),
                ("events","|799|Scan|","|recall","|again","Missing return scan")]:
            damaged = deepcopy(good)
            i, = [i for i,k in enumerate(damaged[field]) if find in k]
            damaged[field][i] = damaged[field][i].replace(old,new)
            with self.subTest(why=why),self.assertRaisesRegex(ValueError,why):
                witness.check_interruption(spec,damaged)
        changed = deepcopy(good)
        changed["requests"][0]["endedS"] -= 1
        with self.assertRaisesRegex(ValueError,"Return clock"):
            witness.check_interruption(spec,changed)
        lost = witness.witnesses()[99652]["reduced"]
        bad = deepcopy(lost["reference"])
        bad["events"] = [z for z in bad["events"] if "|Rescue|" not in z]
        with self.assertRaisesRegex(ValueError,"Missing assistance"):
            witness.check_interruption(witness.spec(lost),bad)

    def test_final_step(self):
        e = witness.road
        left,right = e.NEXT[e.DOCK]
        run = e.final_approach
        self.assertEqual(run(e.DOCK,2,{},set()),[(2,left),(4,e.DOCK)])
        self.assertEqual(run(e.DOCK,2,{1:[(17,2)]*6+[(16,2)],2:[(20,2)]},set()),[(6,left),(8,e.DOCK)])
        self.assertEqual(run(e.DOCK,2,{},set([(17,2)])),[(2,right),(4,e.DOCK)])
        self.assertIsNone(run(e.DOCK,2,{1:[(17,2)],2:[(20,2)]},set()))
        self.assertIsNone(run(e.DOCK,2,{},set([(17,2),(20,2)])))
        self.assertIsNone(run(e.OUT,2,{},set([(20,12)])))
        self.assertEqual(run(e.OUT,2,{},set()),[(2,(20,12)),(4,e.OUT)])
        self.assertEqual(e.route(e.DOCK,e.DOCK,2,{}),[])
        self.assertNotEqual(e.route(e.DOCK,e.DOCK,2,{1:[(21,2)]*11+[(20,2),(19,2),(19,1)]}),[])

    def test_terminal_evidence(self):
        good = witness.witnesses()[24559]["reduced"]["reference"]
        witness.check_dock(good)
        modified = deepcopy(good)
        modified["report"]["expressCart"]["moves"].pop()
        with self.assertRaisesRegex(ValueError,"Physical return"):
            witness.check_dock(modified)
        modified = deepcopy(good)
        modified["events"] = [x.replace("|144|CartBack|","|140|CartBack|") for x in modified["events"]]
        with self.assertRaisesRegex(ValueError,"leg arrival"):
            witness.check_dock(modified)
        modified = deepcopy(good)
        modified["tracks"][0] = "9E1N"
        with self.assertRaisesRegex(ValueError,"Occupied return"):
            witness.check_dock(modified)

    def test_perturbations(self):
        values = witness.schedule()
        self.assertEqual(len(values),1000)
        self.assertEqual(len(set(values)),1000)
        for i,request,failure,duration in values:
            self.assertTrue(witness.FIRST_SCAN[i]<request<failure<witness.FIRST_SCAN[i]+18)
            self.assertTrue(0<duration<=600 or i!=16246)
        for k in witness.FIRST_SCAN:
            need = {599,600} if k==16246 else {599,600,601,-1}
            self.assertTrue(need<={q[-1] for q in values if q[0]==k})
        self.assertEqual([k for k,_,_,_ in values[:4]],[9070,16246,22777,99652])
        for i in [0,1001,True]:
            with self.assertRaisesRegex(ValueError,"Perturbation number"):
                witness.shake(i)
        self.assertEqual(witness.anchors(9)["path"],[[18,20,12],[20,21,12]])
        self.assertEqual(witness.anchors(10)["path"],[[37,19,2],[39,18,2]])

    def test_preserved_controls(self):
        for i,case in witness.witnesses().items():
            base = witness.spec(case["original"])
            now = s.attempt(base)
            old = dict(case["before"],input=now["input"],step=0)
            self.assertEqual(report.compare_before(old,now),1)
            self.assertEqual(report.compare_before(now,now),0)
            with self.assertRaisesRegex(ValueError,"New search input"):
                report.compare_before(old,dict(now,input="replaced"))
            with self.assertRaisesRegex(ValueError,"Previously complete"):
                report.compare_before(now,dict(now,motion=0))
            with self.assertRaisesRegex(ValueError,"Changed repaired"):
                report.compare_before(old,dict(now,digest="evidence"))
            with self.assertRaisesRegex(ValueError,"Unverified repair"):
                report.compare_before(old,dict(now,problem="limit"))

    def test_projection(self):
        import reference_packing as geometry
        from reference_orders import seeded_order

        def inputs():
            yield from geometry.candidate_inputs()
            for i in range(1,1001):
                seq = iter(seeded_order(512,268533000+i))
                def pull(n):
                    return next(seq)%n
                used = []
                depth = 1+pull(4)
                for pos in seeded_order(24,268535000+i)[:1+pull(16)]:
                    x,y = divmod(pos-1,4)
                    u,v,h = 112+pull(81),67+pull(133),57+pull(33)
                    z = 0
                    for _ in range(1+(pull(depth) if i%15==0 else 0)):
                        used.append((x*200,y*200,z,u,v,h))
                        z += h
                size = (50+pull(390),60+pull(240),70+pull(290))
                angles = [(0,90),(90,0),(90,),(0,)][pull(4)]
                yield tuple(used),size,angles,10+pull(161)+.125,5.25
            for y in (0,1):
                for k in range(799,802):
                    stack = ((0,0,0,k,400,200),(k,0,0,1100-k,400,200-y))
                    yield stack,(1000,400,150),(0,90),995.0,5.0
            for load in (994.999,995.0,995.001):
                for h in (1499,1500,1501):
                    yield (), (200,200,h),(0,90),load,5.0

        total = 0
        signature = sha256()
        for n,args in enumerate(inputs(),1):
            expected = geometry.candidates(*args)
            actual = batch.integer_drops(*args,geometry)
            self.assertEqual(s.encode(expected),s.encode(actual))
            signature.update(s.encode([args,expected])+b"\n")
            total += len(actual)
        self.assertEqual((n,total),(1041,286180))
        self.assertEqual(signature.hexdigest(),"8688732ecd426d01749f5f1dce774502a9f9ea83690ae538de19ebeb4b34b0af")

    def test_exact_store(self):
        import reference_packing as g
        import reference_two_arms as pairing
        import reference_run as retrieval
        self.assertIs(pairing.geometry,g)
        self.assertIs(retrieval.grid,g)
        with patch.object(pairing,"geometry",g),patch.object(retrieval,"grid",g):
            saved = batch.enable_candidate_cache()
            get = pairing.geometry.candidates
            args = ([],(120,100,150),(0,90),0,10)
            initial = get(*args)
            initial.clear()
            self.assertEqual(get(*args),g.candidates(*args))
            args[0].append((0,0,0,200,180,100))
            self.assertEqual(get(*args),g.candidates(*args))
            self.assertEqual(get(*args[:3],991,10),[])
            self.assertEqual(get(*args[:3],990.0,10),g.candidates(*args[:3],990.0,10))
            self.assertEqual(get(*args[:2],(90,0),0,10),g.candidates(*args[:2],(90,0),0,10))
            self.assertEqual(get(args[0],(180,100,150),*args[2:]),g.candidates(args[0],(180,100,150),*args[2:]))
            self.assertEqual((saved.cache_info().hits,saved.cache_info().misses),(1,6))
            before = saved.cache_info()
            for sample in [((),[200,110,140],(0,90),0,3), ((),(1.0,1.0,2.0),(0,),0,1),
                           ((),(210,190,250),[0,90],0,3),([[0,0,0,160,140,150]],(200,205,50),(0,),0,4)]:
                self.assertEqual(get(*sample),g.candidates(*sample))
            self.assertEqual(saved.cache_info(),before)
            exact = retrieval.grid.support
            base = ((0,0,0,200,200,150),)
            polygon = [g.rectangle(base[0])]
            upper = (0,0,150,200,200,100)
            self.assertEqual(exact(base,polygon,upper),g.support(base,polygon,upper))
            polygon[0] = ((0,0),(20,0),(20,20),(0,20))
            self.assertEqual(exact(base,polygon,upper),g.support(base,polygon,upper))
            self.assertFalse(exact(base,polygon,upper)[2])
        self.assertIs(pairing.geometry,g)
        self.assertIs(retrieval.grid,g)

    def test_projection_guard(self):
        import reference_packing as g
        import reference_two_arms as pairing
        import reference_run as retrieval
        with patch.object(pairing,"geometry",g),patch.object(retrieval,"grid",g):
            batch.enable_candidate_cache()
            with patch.object(batch,"integer_drops",return_value=()):
                with self.assertRaisesRegex(ValueError,"Candidate projection changed"):
                    retrieval.grid.candidates((),(130,130,210),(0,90),0,1)
        with patch.object(pairing,"geometry",g),patch.object(retrieval,"grid",g):
            batch.enable_candidate_cache()
            lookup = retrieval.grid.candidates
            for i in range(127):
                lookup((),(130,130,210),(0,90),i,1)
            with patch.object(batch,"integer_drops",return_value=()):
                with self.assertRaisesRegex(ValueError,"Candidate projection changed"):
                    lookup((),(130,130,210),(0,90),127,1)
        examples = [(q,k) for q in list(s.SIZES)[:-1] for k in (1,4,7)]
        old = [s.attempt(s.make(q,k)) for q,k in examples]
        with patch.object(pairing,"geometry",g),patch.object(retrieval,"grid",g):
            batch.enable_candidate_cache()
            self.assertEqual(old,[s.attempt(s.make(q,k)) for q,k in examples])

    def test_distance_inputs(self):
        import reference_move as m
        q = m.posture(m.HOME,0)
        other = (*q[:-1],q[-1]+1)
        obstacles = list(m.FIXED)
        value = (100,115,75)
        pile = obstacles+[(0,0,0,230,175,300)]
        cases = [(q,(),obstacles,False),(q,value,obstacles,False),(q,value,pile,False),
                 (q,value,pile,True),(other,value,pile,True),(other,value,pile[::-1],True)]
        oracles = [m.gaps(*args) for args in cases]
        with patch.object(m,"gaps",m.gaps):
            diag = batch.retain_distances()
            for _ in range(2):
                self.assertEqual([m.gaps(*v) for v in cases],oracles)
            self.assertEqual(diag,dict(stored=6,reused=6,checked=1))
            pile[-1] = (1,0,0,230,175,300)
            m.gaps(*cases[3])
            self.assertEqual(diag["stored"],7)

    def test_distance_rechecks(self):
        import reference_move as m
        args = (m.posture(m.HOME,0),(),list(m.FIXED),False)
        with patch.object(m,"gaps",side_effect=[(1,2,3,4),(1,2,3,4),(4,3,2,1)]):
            diag = batch.retain_distances()
            for _ in range(1022):
                self.assertEqual(m.gaps(*args),(1,2,3,4))
            self.assertEqual(diag,dict(stored=1,reused=1021,checked=1))
            with self.assertRaisesRegex(ValueError,"Distance projection changed"):
                m.gaps(*args)

    def test_motion_repeated(self):
        import reference_run as r
        example = list(r.cases())[2]
        original = r.Recall

        def observe():
            steps = []
            final = {}
            samples = []
            direct = r.motion.Trial.check
            def record(trial,q,load,obstacles,joint):
                value = direct(trial,q,load,obstacles,joint)
                samples.append((q,load,tuple(obstacles),joint,value,trial.near,trial.link,trial.held))
                return value
            with patch.object(r.motion,"plan",wraps=r.motion.plan) as moves, patch.object(r,"audit",wraps=r.audit) as audits:
                with patch.object(r.motion.Trial,"check",record):
                    result = r.run(*example,trace=steps,snapshot=final)
                self.assertEqual(len(samples),2721)
                self.assertEqual(sum(sample[3] for sample in samples),2511)
                return result,steps,final,samples,moves.call_count,audits.call_count

        plain = observe()
        self.assertEqual(plain[-2:],(6,9))
        with patch.object(r,"Recall",original),patch.object(r.motion,"gaps",r.motion.gaps):
            proposals = batch.retain_proposals()
            calls = batch.retain_distances()
            self.assertEqual(observe(),plain)
            self.assertEqual(len(proposals),1)
            first = calls["stored"]+calls["reused"]
            before = calls["reused"]
            # A hit must still do the six physical checks and nine stock audits.
            with patch.object(original,"arrange",side_effect=AssertionError):
                self.assertEqual(observe(),plain)
            self.assertEqual(len(proposals),1)
            # Only the four hypothetical grasp queries inside the proposal
            # disappear. The full 2721-sample physical trace is compared above.
            self.assertEqual((first,calls["stored"]+calls["reused"]-first),(2731,2727))
            self.assertGreater(calls["reused"],before)

    def test_proposal_identity(self):
        import reference_run as r
        example = list(r.cases())[1]
        old = r.Recall

        def source(box,blocked):
            box.near = True
            box.fill = True
            return [("PlaceBack",5,(0,0,0,100,110,120),0)]

        with patch.object(r,"Recall",old),patch.object(old,"arrange",source):
            proposals = batch.retain_proposals()
            value = r.Recall(*example)
            first = value.arrange(set())
            first.clear()
            again = r.Recall(*example)
            second = again.arrange(set())
            self.assertEqual(len(second),1)
            second.clear()
            self.assertEqual(len(r.Recall(*example).arrange(set())),1)
            self.assertTrue(again.near and again.fill)
            self.assertEqual(len(proposals),1)
            r.Recall(*example).arrange({1})
            variant = r.Recall(*example)
            variant.excluded.add((4,(0,0,0,100,110,120)))
            variant.arrange(set())
            order = r.Recall(*example)
            order.deck[1] = order.deck.pop(1)
            order.arrange(set())
            self.assertEqual(len(proposals),4)
            for i in range(129):
                r.Recall(*example).arrange({5,i})
            self.assertEqual(len(proposals),128)

        def bad(box,blocked):
            box.store.clear()
            box.retries += 1
            return []
        with patch.object(r,"Recall",old),patch.object(old,"arrange",bad):
            batch.retain_proposals()
            with self.assertRaisesRegex(ValueError,"Unexpected proposal side effect"):
                r.Recall(*example).arrange(set())

    def test_scope(self):
        self.assertTrue({"tools/compare_witness.m","tools/stress_witness.py",
                         "tests/fixtures/stress_reduced.json"}<=set(pkg.FILES))
        self.assertIn("tools/compare_witness.m",pkg.MODEL_TOOLS)
        self.assertTrue({"tools/stress_cases.py","tools/stress_batch.py","tools/reference_stress.py",
                         "tools/stress_report.py","tools/verify_stress.py","tools/compare_stress.m",
                         "tests/stressTest.m","tests/fixtures/stress.json","docs/review_v60.md"}<=set(pkg.FILES))
        self.assertIn("tools/compare_stress.m",pkg.MODEL_TOOLS)
        self.assertEqual(sha256(s.FIXTURE.read_bytes()).hexdigest(),
                         "b27e4b022d6717a52a0cb88f6a7116233d3cb59f48659eef38014967b603a222")
        for path in ("tools/stress_cases.py","tools/stress_batch.py","tools/stress_report.py",
                     "tools/reference_stress.py","tools/compare_stress.m"):
            self.assertNotRegex(pkg.read_member(path).decode(),r"data/raw|loadBedBpp|gateOrders|tuningOrders|"
                                r"finalOrders|source_data\(|search\.make\(|\.dataset\(")
        self.assertIn(b"rap.pilotOrder(",pkg.read_member("tools/compare_stress.m"))
        self.assertNotRegex(pkg.read_member("tools/stress_report.py").decode(),
                            r"search\.run\(|progress\.run\(|s\.attempt\(|\.walk_group\(|\.choose\(")
