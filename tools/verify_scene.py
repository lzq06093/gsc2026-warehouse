"""Offline reconstruction and scope checks for the warehouse overview."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest

import package_t1 as pkg
import reference_scene as ref
import reference_two_arms as arms


class SceneChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = list(ref.controls())
        cls.film = cls.samples[-1][1]["cases"][-1]

    def test_projections(self):
        for path, data in self.samples:
            result = ref.process(data)
            self.assertEqual(ref.encode(result), path.read_bytes())
            self.assertEqual(len(result["cases"]), 4)
            self.assertEqual(sum(len(c["scenes"]) for c in result["cases"]), 287)
            for source, case in zip(data["cases"], result["cases"], strict=True):
                n = sum(len(o["boxes"]) for o in source["orders"])
                for s in case["scenes"]:
                    self.assertEqual(sum(s["counts"]), n)
                    self.assertEqual(len(s["boxes"]), n-s["counts"][0]-s["counts"][-1])
                    self.assertEqual(s["pallets"], sorted(s["pallets"]))

    def test_additional_warehouses(self):
        for file, size in (("two_arm_gaps", (6, 1192, 270)), ("scene_film", (1, 674, 159))):
            path = ref.FIX/(file+".json")
            cases = json.loads(path.read_bytes())["cases"]
            self.assertEqual((len(cases), sum(len(c["events"]) for c in cases),
                              sum(len(c["jobs"]) for c in cases)), size)
            records = [{key: c[key] for key in arms.INPUTS} for c in cases]
            rebuilt = arms.supplemental_record(dict(schema="two-arms/1", cases=records))
            self.assertEqual(arms.encode(rebuilt), path.read_bytes())
            for case in cases:
                source = {key: case[key] for key in arms.INPUTS}
                self.assertEqual(arms.simulate(source), case)
                if case["name"] == "s700122":
                    self.assertEqual(case["events"][-1], "29|1976|RobotRecovery|R3|||||")

    def test_read_only_sampling(self):
        source = deepcopy(self.film)
        times = sorted({int(row.split("|")[1]) for row in source["events"]})
        projected = ref.reconstruct(dict(source, times=times))
        sparse = ref.reconstruct(dict(source, times=times[::13]))
        self.assertEqual(projected["scenes"][::13], sparse["scenes"])
        self.assertEqual(source, self.film)
        frames = {s["timeS"]: s for s in projected["scenes"]}
        self.assertEqual(frames[1200]["truck"], 1)
        self.assertEqual(frames[1800]["truck"], 0)
        self.assertEqual(frames[1800]["counts"][-1], 33)
        self.assertEqual(frames[3600]["counts"][-1], 104)
        self.assertEqual(list(ref.positions((1, 1), "2E", [0, 1, 2, 7])), [(1, 1), (2, 1), (3, 1), (3, 1)])

    def test_scene_inputs(self):
        for times in ([-1], [0, 0], [8, 7], [0.5], [True], [3601]):
            with self.subTest(times=times), self.assertRaisesRegex(ValueError, "SceneInput"):
                ref.reconstruct(dict(self.film, times=times))
        with tempfile.TemporaryDirectory(dir=pkg.ROOT/"out") as folder:
            a, b = Path(folder)/"in.json", Path(folder)/"out.json"
            for path, data in self.samples:
                a.write_bytes(ref.encode(data))
                ref.main(["--input", str(a), "--output", str(b)])
                self.assertEqual(path.read_bytes(), b.read_bytes())

    def test_scene_evidence(self):
        source = deepcopy(self.film)
        source["times"] = [1338]
        original = ref.reconstruct(source)["scenes"][0]
        self.assertEqual(original["counts"], [0, 11, 9, 5, 4, 76, 2, 1, 0, 0])
        self.assertEqual(original["pending"], ["L03-024"])
        self.assertEqual([a[0] for a in original["arms"]], ["place", "scan"])
        source["requests"] = []
        self.assertEqual(ref.reconstruct(source)["scenes"][0]["pending"], [])
        source["tracks"][0] = "1."
        self.assertNotEqual(ref.reconstruct(source)["scenes"][0]["robots"], original["robots"])

    def test_scene_scope(self):
        m = pkg.load_manifest()
        files = {"src/+rap/"+f+".m" for f in ("warehouseScene", "sceneLayout", "drawWarehouse", "decideWarehouse")}
        files.update({"tests/sceneTest.m", "tests/twoArmTest.m"})
        files.update("tests/fixtures/"+f+".json" for f in ("two_arm_gaps", "scene_film", "scene_expected", "scene_more"))
        tools = {"tools/film_warehouse.m", "tools/compare_two_arms.m"}
        self.assertTrue(files <= set(m["stages"]["S1"]["files"]))
        self.assertTrue(tools <= set(pkg.MODEL_TOOLS))
        self.assertTrue((files | tools | {"tools/verify_scene.py", "tools/reference_scene.py",
                                         "docs/warehouse_view.md", "docs/review_v62.md"}) <= set(pkg.FILES))
        for key, stage in m["stages"].items():
            self.assertTrue(tools.isdisjoint(stage["files"]))
            if key not in ("S1", "S9", "S10", "S14", "S15", "S16", "S17", "S18"):
                self.assertTrue(files.isdisjoint(stage["files"]))
        source = pkg.read_member("src/+rap/warehouseScene.m").decode()
        self.assertEqual(set(re.findall(r"\bW\.(\w+)", source)),
                         {"twoArms", "timeS", "map", "ids", "log", "deckLog", "armCalls", "requests", "big", "oversize", "priorityTrace", "cartTrace", "faultLog"})
        self.assertEqual(source.count("W.big"), 1)
        self.assertIn("S(k).heavy = W.ids(W.big);", source)
        self.assertIn("rap.robotTracks(W)", source)
        self.assertNotRegex(source, r"applyWarehouse|runWarehouse|decideWarehouse")
        self.assertNotIn("docs/review_v30.md", pkg.FILES)
        self.assertFalse(any(s.endswith((".mp4", ".png")) for s in pkg.FILES))

    def test_queue_fix(self):
        after = pkg.read_member("src/+rap/decideWarehouse.m").decode()
        guarded = 'if kind=="Return" && W.request(i)\n    W = rap.flowState(W,i,"InProgress");'
        self.assertEqual(after.count(guarded), 1)
        after = after.replace(guarded, guarded.replace(" && W.request(i)", ""))
        self.assertEqual(hashlib.sha256(after.encode()).hexdigest(),
                         "c44518c88f183968aff817959b8792874cda31bad92a25ca0cfdfe008caed5ae")
        self.assertEqual(after.count("    if isfield(W,'jitter')\n        if W.failed(r)\n            W.jitter.padding(r) = 0;\n        end\n        dwell = dwell+W.jitter.padding(r);\n    end\n    if ~W.failed(r) && due>t && due-dwell<=t"),1)
        after = after.replace("    if isfield(W,'jitter')\n        if W.failed(r)\n            W.jitter.padding(r) = 0;\n        end\n        dwell = dwell+W.jitter.padding(r);\n    end\n    if ~W.failed(r) && due>t && due-dwell<=t","    if ~W.failed(r) && due>t && due-dwell<=t")
        self.assertEqual(after.count("            (isfinite(job.pickedS) && W.dropDue(r)-W.map.time.dropS<=W.timeS) || ...\n            (isfield(W,'jitter') && W.jitter.padding(r)>0 && isfinite(job.pickedS))"),1)
        after = after.replace("            (isfinite(job.pickedS) && W.dropDue(r)-W.map.time.dropS<=W.timeS) || ...\n            (isfield(W,'jitter') && W.jitter.padding(r)>0 && isfinite(job.pickedS))","            (isfinite(job.pickedS) && W.dropDue(r)-W.map.time.dropS<=W.timeS)")
        after = after.replace("            W = fillLanes(W);\n            if isfield(W,'fault')\n                W = rap.exchangeFullFeeds(W);\n            end\n            if isfield(W,'supply')", "            W = fillLanes(W);\n            if isfield(W,'supply')")
        needle = 'for i = find(string({W.events.type})=="TaskCompletion")'
        self.assertEqual(after.count(needle), 1)
        after = after.replace("    robots = free(rap.assignRobots(distances));\n    if isfield(W,'power')\n        [W,declined] = rap.batteryReserve(W,tasks,robots);\n        if declined\n            continue\n        end\n    end", "    robots = free(rap.assignRobots(distances));")
        after = after.replace("    free = find(~W.failed & W.robotJobs==0);\n    if isfield(W,'power')\n        free = free(~W.power.forced(free));\n    end", "    free = find(~W.failed & W.robotJobs==0);")
        after = after.replace("if isfield(W,'power')\n    W.batteryLog.starts(end+1) = struct('boxId',W.ids(i),'robot',robot,'assignedS',W.timeS, ...\n        'fromCell',from,'toCell',to);\nend\nW.robotJobs(robot) = numel(W.jobs);", "W.robotJobs(robot) = numel(W.jobs);")
        after = after.replace("    W = handleRequests(W);\n    if isfield(W,'power')\n        W = rap.batteryQueue(W);\n    end\n    W = restoreTraffic(W);", "    W = handleRequests(W);\n    W = restoreTraffic(W);")
        after = after.replace("    W.fault.claimed(i) = false;\n", "")
        after = after.replace("            W = fillLanes(W);\n            if isfield(W,'supply')\n                W = rap.supplyRound(W);\n            end\n            [W,repeat] = rap.decideArms(W);", "            W = fillLanes(W);\n            [W,repeat] = rap.decideArms(W);")
        after = after.replace("        if isfield(W,'supply')\n            W.supply.held = W.feed;\n        end\n        W = rap.islandDispatch(W);", "        W = rap.islandDispatch(W);")
        # Recover v31 exactly, retaining the v30 empty-queue regression fingerprint.
        edits = (
            ("    if isfield(W,'fault')\n        W.faultLog.finalPlaces = [W.boxes.place];\n    end\n", ""),
            ("if isfield(W,'fault')\n    gone = find(W.fault.reserve & W.returning);\n    W.shelf(ismember(W.shelf,gone)) = 0;\n    W.fault.reserve(gone) = false;\nend\nfor r = find(W.robotJobs>0)\n    j = W.robotJobs(r);", "for r = find(W.robotJobs>0)\n    j = W.robotJobs(r);"),
            ("slot = find(W.lanes == 0 & available,1);\n    W.lanes(slot) = W.waiting(1);\n    if isfield(W,'fault')\n        W.admitLog(end+1,:) = [W.timeS slot W.waiting(1) numel(W.deckLog)];\n    end", "W.lanes(find(W.lanes == 0,1)) = W.waiting(1);"),
            ("available = true(1,numel(W.lanes));\nif isfield(W,'fault')\n    available = ~rap.offline(W,\"A\"+string(1:numel(W.lanes)));\nend\nwhile any(W.lanes == 0 & available)\n    if isempty(W.waiting)", "while any(W.lanes == 0)\n    if isempty(W.waiting)"),
            ("            elseif a.kind==\"Store\" && ~(isfield(W,'fault') && W.fault.reserve(a.box))\n                W.shelf(W.shelf==a.box) = 0;", "            elseif a.kind==\"Store\"\n                W.shelf(W.shelf==a.box) = 0;"),
            ("    if isfield(W,'cart') && ~rap.offline(W,\"E1\")\n        W = rap.cartReset(W,forced);", "    if isfield(W,'cart')\n        W = rap.cartReset(W,forced);"),
            ("forced = isfield(W,'cart') && ~rap.offline(W,\"E1\") && W.cart.mode", "forced = isfield(W,'cart') && W.cart.mode"),
            ("if isfield(W,'fault')\n    W.fault.reserve(i) = false;\n    W.faultLog.started(end+1) = struct('timeS',W.timeS,'robot',robot,'boxId',W.ids(i), ...\n        'kind',kind,'target',W.map.names(destination),'pickS',at);\nend\nW.robotJobs(robot) = numel(W.jobs);", "W.robotJobs(robot) = numel(W.jobs);"),
            ("if isfield(W,'fault') && ~isempty(W.orders(m).palletIds)\n    for key = 1:numel(plan.pallets)\n        plan.pallets(key).palletId = order.orderId+compose(\"-P%02d\",numel(W.orders(m).palletIds)+key);\n    end\nend\nW.orders(m).palletIds = [W.orders(m).palletIds plan.pallets.palletId];", "W.orders(m).palletIds = [plan.pallets.palletId];"),
            ("if isfield(W,'fault')\n    idx = idx(~W.fault.manual(idx));\n    if isfield(W,'cart')\n        idx = idx(~W.cart.collected(idx));\n    end\nend\nif isempty(idx)\n    W.orders(m).state = \"Empty\";\n    if isfield(W,'fault') && ~isempty(rap.flowRemaining(W,m))\n        W.orders(m).state = \"Released\";\n    end", "if isempty(idx)\n    W.orders(m).state = \"Empty\";"),
            ("    if isfield(W,'cart') && ~rap.offline(W,\"E1\") && (W.cart.mode==\"route\" || ~rap.offline(W,\"U2\"))\n        W = rap.cartStep(W);", "    if isfield(W,'cart')\n        W = rap.cartStep(W);"),
            ("    if isfield(W,'fault')\n        W = rap.faultPrune(W);\n    end\n    W = handleRequests(W);", "    W = handleRequests(W);"),
            ("        W.changeTrace = struct('states',[W.orders.state],'dueS',[W.orders.dueS],'classes',W.edit.classes);\n", ""),
            ("if isfield(W,'requests')\n    if isfield(W,'edit')\n        W = rap.returnContext(W,true);\n    end\n    W = handleRequests(W);", "if isfield(W,'requests')\n    W = handleRequests(W);"),
            ("    W = dispatchTraffic(W,active);\n    if isfield(W,'edit')\n        W.edit.cancelled = W.edit.cancelled | [W.orders.state]==\"Empty\";\n        for m = find(W.edit.cancelled)\n            W.orders(m).state = \"Cancelled\";\n        end\n        W = rap.returnContext(W,false);\n    end\n    return\nend\nif isfield(W,'traffic')\n    W = restoreTraffic(W);", "    W = dispatchTraffic(W,active);\n    return\nend\nif isfield(W,'traffic')\n    W = restoreTraffic(W);"),
            ("    idx = idx([W.boxes(idx).arrived] & ~W.returning(idx));\n    if isfield(W,'edit')\n        idx = idx(~W.edit.kept(idx));\n    end", "    idx = idx([W.boxes(idx).arrived] & ~W.returning(idx));"),
            ("if isfield(W,'edit')\n    for i = W.edit.prune\n        p = find(cellfun(@(s) any(s==i),W.sequence),1);\n        if ~isempty(p)\n            W = rap.removePlanned(W,p,i);\n            W.returning(i) = false;\n        end\n    end\n    W.edit.prune = zeros(1,0);\nend\nfor r = find(W.robotJobs>0)\n    j = W.robotJobs(r);\n    job = W.jobs(j);\n    i = find(W.assigned==j,1);", "for r = find(W.robotJobs>0)\n    j = W.robotJobs(r);\n    job = W.jobs(j);\n    i = find(W.assigned==j,1);"),
            ("    W = handleRequests(W);\n    W = restoreTraffic(W);\n    if isfield(W,'cart')\n        W = rap.cartStep(W);\n    end", "    W = handleRequests(W);\n    W = restoreTraffic(W);"),
            ("forced = isfield(W,'cart') && W.cart.mode==\"route\" && ~W.cart.escalated && ...\n    t-W.cart.since>=W.map.express.escalateS;\nif W.resetRoutes || forced\n    W = invalidate(W);\n    if isfield(W,'cart')\n        W = rap.cartReset(W,forced);\n    end\nend", "if W.resetRoutes\n    W = invalidate(W);\nend"),
            ("    if W.processed(i) || ~b.arrived || (isfield(W,'cart') && W.cart.lift==i)", "    if W.processed(i) || ~b.arrived"),
            ("        W = rap.islandDispatch(W);\n    end\n    if isfield(W,'levels')\n        W = rap.priorityStep(W,@releaseOrder);\n    end\n    if isfield(W,'twoArms')", "        W = rap.islandDispatch(W);\n    end\n    if isfield(W,'twoArms')"),
            ("        active = W.admissions(ismember(W.admissions,W.lanes));\n        if isfield(W,'levels') && ~isempty(active)\n            [~,owners] = ismember([W.pallets(active).orderId],[W.orders.orderId]);\n            fast = W.levels(owners)==1;\n            active = [active(fast) active(~fast)];\n        end", "        active = W.admissions(ismember(W.admissions,W.lanes));"),
            ("function W = fillLanes(W)\nif isfield(W,'levels')\n    W = rap.priorityFill(W);\n    return\nend\nif isfield(W,'big')", "function W = fillLanes(W)\nif isfield(W,'big')"),
            ("function W = fillLanes(W)\nif isfield(W,'big')\n    W = rap.heavyFill(W,@releaseOrder);\n    return\nend\n", "function W = fillLanes(W)\n"),
            ("    W = restoreTraffic(W);\n    if isfield(W,'islands')\n        W = rap.islandDispatch(W);\n    end\n    if isfield(W,'twoArms')", "    W = restoreTraffic(W);\n    if isfield(W,'twoArms')"),
            ("\n        if isfield(W,'islands')\n            W = rap.islandDispatch(W,active);\n        end", ""),
            (" && ~isfield(W,'islands')", ""),
            ("\nif isfield(W,'islands')\n    [W,tasks] = rap.islandBatch(W,skip,limit);\n    return\nend", ""),
            ("\n            if isfield(W,'islands')\n                present = present & ~startsWith([W.boxes(W.members{m}).place],\"IN-\");\n            end", ""),
        )
        for added, original in edits:
            self.assertEqual(after.count(added), 1)
            after = after.replace(added, original)
        prior = after.replace(needle, 'for i = find([W.events.type]=="TaskCompletion")')
        self.assertEqual(hashlib.sha256(prior.encode()).hexdigest(),
                         "ed12184cba97e725cf663ff324824a49e759e4ef11f48802aac0e1a052aed169")
