"""Offline safety gate verification, including exact contact feasibility."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
import re
import unittest

import package_t1 as package
import reference_safety as oracle

GATE = "src/+rap/safetyGate.m"
FORCE = "src/+rap/forceBalance.m"
DECK = "src/+rap/palletIssues.m"
FIXTURE = "tests/fixtures/safety_expected.json"


class SafetyChecks(unittest.TestCase):
    def test_gate_boundaries(self):
        matlab = {GATE, FORCE, DECK, "tests/safetyTest.m"}
        spec = package.load_manifest()["stages"]
        self.assertTrue(matlab | {FIXTURE} <= set(spec["S1"]["files"]))
        for name in ("S2", "S4", "S5", "S6"):
            self.assertFalse((matlab | {FIXTURE}) & set(spec[name]["files"]))
        self.assertTrue({"tools/reference_safety.py", "tools/verify_safety.py",
                         "docs/safety_gate.md", "docs/review_v71.md"} <= set(package.FILES))
        source = {key: package.read_member(key).decode() for key in matlab}
        # Verify the entire prior collector after reversing only the suite registration.
        probe = package.read_member("src/+rap/probeS1.m").decode()
        v70 = probe.replace(
            "packSearch = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','packSearchTest.m'));\n", ""
        ).replace(" || isempty(packSearch)", "").replace(
            "All sixty project suites", "All fifty-nine project suites"
        ).replace(" reshape(packSearch,1,[])", "")
        self.assertEqual(sha256(v70.encode()).hexdigest(),
                         "0ddb188c39976d669f153805e1524784e7ae40df50ff0f073ef251e9ae13a3be")
        v65 = v70.replace(
            "ciSmoke = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','ciSmokeTest.m'));\n", ""
        ).replace(" || isempty(ciSmoke)", "").replace(
            "All fifty-nine project suites", "All fifty-eight project suites"
        ).replace(" reshape(ciSmoke,1,[])", "")
        self.assertEqual(sha256(v65.encode()).hexdigest(),
                         "5f2fc75ab501160f93a7eea95b06d7cc41e103e7e883840cac22f6486200af57")
        v64 = v65.replace(
            "allRules = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','allRulesTest.m'));\n", ""
        ).replace(" || isempty(allRules)", "").replace(
            "All fifty-eight project suites", "All fifty-seven project suites"
        ).replace(" reshape(allRules,1,[])", "")
        self.assertEqual(sha256(v64.encode()).hexdigest(),
                         "1285b5c461c0e63aac8ab19698a5c3cd008f00b7a7a67fc3731063cba46b6499")
        v63 = v64.replace(
            "freeRebuild = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','freeRebuildTest.m'));\n", ""
        ).replace(" || isempty(freeRebuild)", "").replace(
            "All fifty-seven project suites", "All fifty-six project suites"
        ).replace(" reshape(freeRebuild,1,[])", "")
        self.assertEqual(sha256(v63.encode()).hexdigest(),
                         "a0e77173fc7f1fdf0950c9b42205bb0febb203bf4588bd8ee198fd4a8084293e")
        v62 = v63.replace(
            "poolChoice = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','poolChoiceTest.m'));\n", ""
        ).replace(" || isempty(poolChoice)", "").replace(
            "All fifty-six project suites", "All fifty-five project suites"
        ).replace(" reshape(poolChoice,1,[])", "")
        self.assertEqual(sha256(v62.encode()).hexdigest(),
                         "4dbad450e9991229c5a1815cb78174e71669f0823582e6ada092096fbf13e3f2")
        v61 = v62.replace(
            "fairBaseline = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','fairBaselineTest.m'));\n", ""
        ).replace(" || isempty(fairBaseline)", "").replace(
            "All fifty-five project suites", "All fifty-four project suites"
        ).replace(" reshape(fairBaseline,1,[])", "")
        self.assertEqual(sha256(v61.encode()).hexdigest(),
                         "bdff770a39364edcea2c384b119a014cfe00523b263aac438c312feb6a7d5551")
        v60 = v61.replace(
            "cartScan = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','cartScanTest.m'));\n", ""
        ).replace(" || isempty(cartScan)", "").replace(
            "All fifty-four project suites", "All fifty-three project suites"
        ).replace(" reshape(cartScan,1,[])", "")
        self.assertEqual(sha256(v60.encode()).hexdigest(),
                         "b4946c5fb6fc9993eaf062ce932b89e14f058b870b0eba687cc203ab47918861")
        v59 = v60.replace(
            "property = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','propertyTest.m'));\n", ""
        ).replace(" || isempty(property)", "").replace(
            "All fifty-three project suites", "All fifty-two project suites"
        ).replace(" reshape(property,1,[])", "")
        self.assertEqual(sha256(v59.encode()).hexdigest(),
                         "7ddb36e17217c8eb3ed9cedae4e638377c23186c2100e9218cae87213bd49d48")
        v58 = v59.replace(
            "speed = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','speedTest.m'));\n", ""
        ).replace(" || isempty(speed)", "").replace(
            "All fifty-two project suites", "All fifty-one project suites"
        ).replace(" reshape(speed,1,[])", "")
        self.assertEqual(sha256(v58.encode()).hexdigest(),
                         "68b41bce0394b8b0be75b7c0b15d735163f8f1f90cf6a9bca0a61e75a41ce8b8")
        v57 = v58.replace(
            "orbit = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','orbitTest.m'));\n", ""
        ).replace(" || isempty(orbit)", "").replace(
            "All fifty-one project suites", "All fifty project suites"
        ).replace(" reshape(orbit,1,[])", "")
        self.assertEqual(sha256(v57.encode()).hexdigest(),
                         "b3628b0e7c4d67d3386ce9958c426e7c398bfcbc0534acf196b782be9695d2b4")
        v55 = v57.replace(
            "capacity = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','capacityTest.m'));\n", ""
        ).replace(" || isempty(capacity)", "").replace(
            "All fifty project suites", "All forty-nine project suites"
        ).replace(" reshape(capacity,1,[])", "")
        self.assertEqual(sha256(v55.encode()).hexdigest(),
                         "69684fd7e67481b4e702ca270ffa6ec9af0f58dfac8cb17a08629ce0b062af88")
        v52 = v55.replace(
            "stress = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','stressTest.m'));\n", ""
        ).replace(" || isempty(stress)", "").replace(
            "All forty-nine project suites", "All forty-eight project suites"
        ).replace(" reshape(stress,1,[])", "")
        self.assertEqual(sha256(v52.encode()).hexdigest(),
                         "0ac464eb0bb77066b451a7085fb4ad6e4d8984532f57ec84d92cf1d61cc82ce3")
        v51 = v52.replace(
            "release = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','releaseTest.m'));\n", ""
        ).replace(" || isempty(release)", "").replace(
            "All forty-eight project suites", "All forty-seven project suites"
        ).replace(" reshape(release,1,[])", "")
        self.assertEqual(sha256(v51.encode()).hexdigest(),
                         "ef24aab61c712240682505f23c3c4812b462a2053ee0cf0e51c81704e71b9aef")
        v50 = v51.replace(
            "ci = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','ciTest.m'));\n", ""
        ).replace(" || isempty(ci)", "").replace(
            "All forty-seven project suites", "All forty-six project suites"
        ).replace(" reshape(ci,1,[])", "")
        self.assertEqual(sha256(v50.encode()).hexdigest(),
                         "bbc398db68d413c95ef8d71ac26651c49d85c3d26e3982713d058571209079d1")
        v49 = v50.replace(
            "statistics = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','statisticsTest.m'));\n", ""
        ).replace(" || isempty(statistics)", "").replace(
            "All forty-six project suites", "All forty-five project suites"
        ).replace(" reshape(statistics,1,[])", "")
        self.assertEqual(sha256(v49.encode()).hexdigest(),
                         "283fd32b9423472845a2602736527d1237d7379e72dbf80de247321938603129")
        v48 = v49.replace(
            "weakSpot = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','weakSpotTest.m'));\n", ""
        ).replace(" || isempty(weakSpot)", "").replace(
            "All forty-five project suites", "All forty-four project suites"
        ).replace(" reshape(weakSpot,1,[])", "")
        self.assertEqual(sha256(v48.encode()).hexdigest(),
                         "2fdfb8296df6a44c2c6d47433f86660c326a40c9fe4337efeb5914bcf6fc2f59")
        v47 = v48.replace(
            "executionOrder = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','executionOrderTest.m'));\nwarehouseSmoke = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','warehouseSmokeTest.m'));\n", ""
        ).replace(" || isempty(executionOrder) || isempty(warehouseSmoke)", "").replace(
            "All forty-four project suites", "All forty-two project suites"
        ).replace(" reshape(executionOrder,1,[]) reshape(warehouseSmoke,1,[])", "")
        self.assertEqual(sha256(v47.encode()).hexdigest(),
                         "5331cac4679b3f2edca6ed347e1e09ed80862d08a9df2e9c4187429cc4948bc8")
        v46 = v47.replace(
            "jitter = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','jitterTest.m'));\nflowExperiment = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','flowExperimentTest.m'));\n", ""
        ).replace(" || isempty(jitter) || isempty(flowExperiment)", "").replace(
            "All forty-two project suites", "All forty project suites"
        ).replace(" reshape(jitter,1,[]) reshape(flowExperiment,1,[])", "")
        self.assertEqual(sha256(v46.encode()).hexdigest(),
                         "77619e78f019492b08726b15ec02691772f59cf2abc5e033c3f8b267061aaee9")
        v45 = v46.replace(
            "finalLock = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','finalLockTest.m'));\nercExperiment = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','ercExperimentTest.m'));\nrepair = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','repairTest.m'));\n", ""
        ).replace(" || isempty(finalLock) || isempty(ercExperiment) || isempty(repair)", "").replace(
            "All forty project suites", "All thirty-seven project suites"
        ).replace(" reshape(finalLock,1,[]) reshape(ercExperiment,1,[]) reshape(repair,1,[])", "")
        self.assertEqual(sha256(v45.encode()).hexdigest(),
                         "be16774226e9983d31cfe881e99d96e06ec052da9f99fb280bafe3b0f283dc81")
        v44 = v45.replace(
            "gate4 = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','gate4Test.m'));\n", ""
        ).replace(" || isempty(gate4)", "").replace(
            "All thirty-seven project suites", "All thirty-six project suites"
        ).replace(" reshape(gate4,1,[])", "")
        self.assertEqual(sha256(v44.encode()).hexdigest(),
                         "a47a509f291f623d10749859e9bed2667b94105b04e4b546fa5a92594ae24591")
        v43 = v44.replace(
            "stall = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','stallTest.m'));\n", ""
        ).replace(" || isempty(stall)", "").replace(
            "All thirty-six project suites", "All thirty-five project suites"
        ).replace(" reshape(stall,1,[])", "")
        self.assertEqual(sha256(v43.encode()).hexdigest(),
                         "901f4c9517d31e0f3396d5ae5342ed6ab48b32ac579fff7c3e1422f8583acfcb")
        v42 = v43.replace(
            "supply = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','supplyTest.m'));\n", ""
        ).replace(" || isempty(supply)", "").replace(
            "All thirty-five project suites", "All thirty-four project suites"
        ).replace(" reshape(supply,1,[])", "")
        self.assertEqual(sha256(v42.encode()).hexdigest(),
                         "da2be8c1d6b28a633ef14ced65400e3f72e165256e65364a7aa7d3c08841cc05")
        v41 = v42.replace(
            "battery = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','batteryTest.m'));\n", ""
        ).replace(" || isempty(battery)", "").replace(
            "All thirty-four project suites", "All thirty-three project suites"
        ).replace(" reshape(battery,1,[])", "")
        self.assertEqual(sha256(v41.encode()).hexdigest(),
                         "fc350b1f70eca8bdca8a0e2188a8d4b9eeb36632bc8b5168798f8dd4e38398f8")
        v40 = v41.replace(
            "fault = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','faultTest.m'));\n", ""
        ).replace(" || isempty(fault)", "").replace(
            "All thirty-three project suites", "All thirty-two project suites"
        ).replace(" reshape(fault,1,[])", "")
        self.assertEqual(sha256(v40.encode()).hexdigest(),
                         "47064e41531ab46d432bb9e49adb89c791cd338ceb9890daf6e4b2b00e5ef905")
        v39 = v40.replace(
            "orderChange = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','orderChangeTest.m'));\n", ""
        ).replace(" || isempty(orderChange)", "").replace(
            "All thirty-two project suites", "All thirty-one project suites"
        ).replace(" reshape(orderChange,1,[])", "")
        self.assertEqual(sha256(v39.encode()).hexdigest(),
                         "7580bb2841621d1921c0fb1fdb11a4f15e6f318cb2365f19ad1dfb622248175f")
        v38 = v39.replace(
            "expressCart = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','expressCartTest.m'));\n", ""
        ).replace(" || isempty(expressCart)", "").replace(
            "All thirty-one project suites", "All thirty project suites"
        ).replace(" reshape(expressCart,1,[])", "")
        self.assertEqual(sha256(v38.encode()).hexdigest(),
                         "847df2c5eeecbf7455072478a81a0f5b1ac7d1b0095efa8a3c6a3c86c9c91fa1")
        v37 = v38.replace(
            "priority = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','priorityTest.m'));\n", ""
        ).replace(" || isempty(priority)", "").replace(
            "All thirty project suites", "All twenty-nine project suites"
        ).replace(" reshape(priority,1,[])", "")
        self.assertEqual(sha256(v37.encode()).hexdigest(),
                         "6eef178d8824fa37093e7ce998526b2bd32891caebf4a7d8612881de388ed110")
        v36 = v37.replace(
            "oversize = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','oversizeTest.m'));\n", ""
        ).replace(" || isempty(oversize)", "").replace(
            "All twenty-nine project suites", "All twenty-eight project suites"
        ).replace(" reshape(oversize,1,[])", "")
        self.assertEqual(sha256(v36.encode()).hexdigest(),
                         "d3fa7fa555002cf269b21c938de8648b6f4c845e239ec51b59e4a367ea5add68")
        v35 = v36.replace(
            "heavy = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','heavyTest.m'));\n", ""
        ).replace(" || isempty(heavy)", "").replace(
            "All twenty-eight project suites", "All twenty-seven project suites"
        ).replace(" reshape(heavy,1,[])", "")
        self.assertEqual(sha256(v35.encode()).hexdigest(),
                         "3057f876ac79aa1f7431d261f6c27c9f2e5ba410cb24978258212e0fd8a0d563")
        v34 = v35.replace(
            "flowGate = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','flowGateTest.m'));\n", ""
        ).replace(" || isempty(flowGate)", "").replace(
            "All twenty-seven project suites", "All twenty-six project suites"
        ).replace(" reshape(flowGate,1,[])", "")
        self.assertEqual(sha256(v34.encode()).hexdigest(),
                         "60a01d4c1431a770acafe81e3febf7277aacf53ba43aae825d3b5bb4fd19060b")
        v33 = v34.replace(
            "islandScene = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','islandSceneTest.m'));\n", ""
        ).replace(" || isempty(islandScene)", "").replace(
            "All twenty-six project suites", "All twenty-five project suites"
        ).replace(" reshape(islandScene,1,[])", "")
        self.assertEqual(sha256(v33.encode()).hexdigest(),
                         "8b01eec7333822877f67bec1a3b60b1f91238349c9e93cf0276e22052246e0c1")
        v32 = v33.replace(
            "rack = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','rackTest.m'));\n", ""
        ).replace(" || isempty(rack)", "").replace(
            "All twenty-five project suites", "All twenty-four project suites"
        ).replace(" reshape(rack,1,[])", "")
        self.assertEqual(sha256(v32.encode()).hexdigest(),
                         "022e8dadb4d4d8c25a7403582a334176cc5c85898a68668b09f7ff78214d8d58")
        v31 = v32.replace(
            "island = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','islandTest.m'));\n", ""
        ).replace(" || isempty(island)", "").replace(
            "All twenty-four project suites", "All twenty-three project suites"
        ).replace(" reshape(island,1,[])", "")
        self.assertEqual(sha256(v31.encode()).hexdigest(),
                         "b4978b5edd72a6b14cafbb06f4d1c9b83554ba69871514385da854c88a2942c7")
        v30 = v31.replace(
            "scene = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','sceneTest.m'));\n", ""
        ).replace(" || isempty(scene)", "").replace(
            "All twenty-three project suites", "All twenty-two project suites"
        ).replace(" reshape(scene,1,[])", "")
        self.assertEqual(sha256(v30.encode()).hexdigest(),
                         "77d6a6ac0d8c7296b4210ec6e32124f3e5a852a14358fed71eba7902f4eb9941")
        v29 = v30.replace(
            "twoArm = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','twoArmTest.m'));\n", ""
        ).replace(" || isempty(twoArm)", "").replace(
            "All twenty-two project suites", "All twenty-one project suites"
        ).replace(" reshape(twoArm,1,[])", "")
        self.assertEqual(sha256(v29.encode()).hexdigest(),
                         "0df8d2e906b57261d398c95f75aafc8eaeaa4f911224c782f6de373695717c1e")
        v28 = v29.replace(
            "recallFlow = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','recallFlowTest.m'));\n", ""
        ).replace(" || isempty(recallFlow)", "").replace(
            "All twenty-one project suites", "All twenty project suites"
        ).replace(" reshape(recallFlow,1,[])", "")
        self.assertEqual(sha256(v28.encode()).hexdigest(),
                         "9ecfb611bdd87fb7b4896390d65094b134a330f996ba4326b9d77fdb3777d341")
        v27 = v28.replace(
            "traffic = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','trafficTest.m'));\n", ""
        ).replace(" || isempty(traffic)", "").replace(
            "All twenty project suites", "All nineteen project suites"
        ).replace(" reshape(traffic,1,[])", "")
        self.assertEqual(sha256(v27.encode()).hexdigest(),
                         "136812896828abd2ebbce5f9af6ae18209db269eef3da2e65c3c328b2ccc21ec")
        v26 = v27.replace(
            "warehouse = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','warehouseTest.m'));\n", ""
        ).replace(" || isempty(warehouse)", "").replace(
            "All nineteen project suites", "All eighteen project suites"
        ).replace(" reshape(warehouse,1,[])", "")
        self.assertEqual(sha256(v26.encode()).hexdigest(),
                         "67b8da4be298efa38483d50784e9dcf13cd52951dbe83d638619a3e16882818f")
        v25 = v26.replace(
            "cellSuite = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','cellTest.m'));\n", ""
        ).replace(" || isempty(cellSuite)", "").replace(
            "All eighteen project suites", "All seventeen project suites"
        ).replace(" reshape(cellSuite,1,[])", "")
        self.assertEqual(sha256(v25.encode()).hexdigest(),
                         "a77646269580b7cb3cef64b86d03fa1b339c3930c6b0bc44968404c47db796b7")
        v24 = v25.replace(
            "newPallet = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','newPalletTest.m'));\n", ""
        ).replace(" || isempty(newPallet)", "").replace(
            "All seventeen project suites", "All sixteen project suites"
        ).replace(" reshape(newPallet,1,[])", "")
        self.assertEqual(sha256(v24.encode()).hexdigest(),
                         "405d326c9a2ee13cf59c97990eda1c16b73d9315dcc6b3961331fb85086c19fa")
        v23 = v24.replace(
            "recallGate = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','recallGateTest.m'));\n", ""
        ).replace(" || isempty(recallGate)", "").replace(
            "All sixteen project suites", "All fifteen project suites"
        ).replace(" reshape(recallGate,1,[])", "")
        self.assertEqual(sha256(v23.encode()).hexdigest(),
                         "9ee6a143c93d9f4f6d06a3d929f0544ff27822a551de4111bd57c5c5329485ae")
        v22 = v23.replace(
            "runSuite = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','runTest.m'));\n", ""
        ).replace(" || isempty(runSuite)", "").replace(
            "All fifteen project suites", "All fourteen project suites"
        ).replace(" reshape(runSuite,1,[])", "")
        self.assertEqual(sha256(v22.encode()).hexdigest(),
                         "a87711aee91a203b56739cdb7906adf9341131db0cf3e723bf05bbd09853df17")
        v21 = v22.replace(
            "move = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','moveTest.m'));\n", ""
        ).replace(" || isempty(move)", "").replace(
            "All fourteen project suites", "All thirteen project suites"
        ).replace(" reshape(move,1,[])", "")
        self.assertEqual(sha256(v21.encode()).hexdigest(),
                         "4371ef60a33d2f46a8d08bb897b7cad0405cdf776c0d537991bd8f1adf847a36")
        v20 = v21.replace(
            "arm = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','armTest.m'));\n", ""
        ).replace(" || isempty(arm)", "").replace(
            "All thirteen project suites", "All twelve project suites"
        ).replace(" reshape(arm,1,[])", "")
        self.assertEqual(sha256(v20.encode()).hexdigest(),
                         "c3a6c229021c96b0ca5999192a36068f107cf70a941a302ec7e90dabf67a4625")
        previous = v20.replace(
            "safety = matlab.unittest.TestSuite.fromFile(fullfile(root,'tests','safetyTest.m'));\n", ""
        ).replace(" || isempty(safety)", "").replace(
            "All twelve project suites", "All eleven project suites"
        ).replace(" ...\n    reshape(safety,1,[])", "")
        self.assertEqual(sha256(previous.encode()).hexdigest(),
                         "052df302c30acfe7f8725d879fabe4d98d6ec828c71693b4a054e8a7ed14a92c")
        self.assertIn("rap.checkPlan(", source[DECK])
        self.assertIn("rap.blockers(", source[GATE])
        self.assertIn("rap.palletIssues(", source[GATE])
        self.assertNotRegex(source[GATE], r"rap\.(applyEvent|recallTasks|forceBalance)\b")
        self.assertEqual(set(re.findall(r"rap\.(\w+)", source[FORCE])), {"config"})
        self.assertIn("lsqnonneg(", source[FORCE])
        self.assertIn("rap:ForceBalance", source[FORCE])
        self.assertIn("rap.seededOrder(", source["tests/safetyTest.m"])
        for text in source.values():
            self.assertNotRegex(text, r"(?i)\b(?:loadBedBpp|gateOrders|tuningOrders|rand|randi|rng|sim)\b")
        self.assertNotIn(b"task brief", package.read_member("docs/recall_model.md").lower())

    def test_load_history_and_legacy_traces(self):
        data = json.loads(package.read_member("tests/fixtures/recall_expected.json"))
        legacy = {k: v for k, v in data.items() if k not in ("graphs", "loads")}
        digest = sha256(json.dumps(legacy, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.assertEqual(digest, "fa824bb8955c84561132c49bdfbbff8be971ebae927128b2de982a1a2db9ea56")
        self.assertGreaterEqual(len(data["loads"]), 10)
        for t in data["loads"]:
            self.assertGreaterEqual(len(t["steps"]), 20)
            decision = [s.split("|") for s in t["steps"][:4]]
            first, retry = decision[:2]
            self.assertEqual([r[1] for r in decision], ["s", "r", "h", "c"])
            self.assertEqual(first[2:10], retry[2:10])
            p = retry[0][-1]
            self.assertEqual([r[0] for r in decision[1:]], ["XL"+p, "FL"+p, "u"+p])
            self.assertNotIn(first[5], ("0", p))
            self.assertEqual({r[5] for r in decision}, {first[5]})
            self.assertEqual([r[4][int(p)-1] for r in decision], list("CCHO"))

    def test_exact_linear_program(self):
        # Independent tiny systems with zero, redundant or incompatible equations.
        self.assertTrue(oracle.feasible([], [], 0))
        self.assertTrue(oracle.feasible([{0: F(2)}, {0: F(3)}], [F(1), F(3, 2)], 1))
        self.assertFalse(oracle.feasible([{0: F(2)}, {0: F(3)}], [F(1), F(2)], 1))
        self.assertFalse(oracle.feasible([{0: F(1)}], [F(-1)], 1))
        self.assertTrue(oracle.feasible([{0: F(1), 1: F(-1)}], [F(-2)], 2))
        self.assertFalse(oracle.feasible([{}], [F(1)], 1))

    def test_twelve_layouts(self):
        rows = oracle.examples()
        self.assertEqual(list(rows), list("ABCDEFGHIJKL"))
        self.assertEqual([name for name, a in rows.items() if oracle.stable(a)], ["K"])
        self.assertEqual([name for name, a in rows.items() if oracle.balanced(a)], list("GIJK"))
        self.assertEqual(oracle.remove(rows["G"], 2), rows["H"])
        self.assertTrue(oracle.balanced(()))
        self.assertTrue(oracle.stable(()))

    def test_random_decks_and_all_removals(self):
        raw = package.read_member(FIXTURE)
        self.assertLessEqual(len(raw), 128*1024)
        self.assertEqual(raw, oracle.expected_bytes())
        data = json.loads(raw)
        self.assertEqual(data["seed"], 20270105)
        self.assertEqual(Counter(t["group"] for t in data["trials"]),
                         {"stable": 40, "drop": 40, "force": 100})
        counts = Counter()
        losses = moves = 0
        for t in data["trials"]:
            rows, flags = t["rows"], t["flags"]
            self.assertTrue(3 <= len(rows) <= 9)
            self.assertEqual(len(flags), 1+len(rows))
            self.assertTrue(set(flags) <= {0, 1, 3})
            for i, (x, y, z, dx, dy, h, w) in enumerate(rows):
                self.assertTrue(all(type(v) is int and v % 50 == 0 for v in rows[i][:6]))
                self.assertTrue(0 <= x < x+dx <= 1200 and 0 <= y < y+dy <= 800)
                self.assertTrue(0 <= z < z+h <= 1500 and type(w) is int and 1 <= w <= 30)
                tops = [c+f for a, b, c, d, e, f, _ in rows[:i]
                        if x < a+d and a < x+dx and y < b+e and b < y+dy]
                self.assertEqual(z, max(tops, default=0))
                self.assertTrue(i == 0 or tops)
            counts.update(flags)
            if t["group"] == "stable" or flags[0] == 3:
                self.assertEqual(set(flags), {3})
            if t["group"] == "force":
                self.assertIn(flags[0], {1, 3})
                losses += 0 in flags
                moves += flags.count(0)
        self.assertEqual([counts[i] for i in range(4)], data["counts"])
        self.assertEqual([losses, moves], [data["losses"], data["lostMoves"]])
        self.assertGreaterEqual(losses, 5)
