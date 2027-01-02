"""Build a deterministic P1 code archive. Strict allowlist, no data directory."""
from __future__ import annotations

import hashlib
from functools import lru_cache
import io
import json
import re
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RELEASE = "v71"
FROZEN = "config/frozen_p1.json"
FROZEN_SHA = "494d496207966693373e7ee7c3529e8649e1fbfe936e28693431cb4225c78960"
NAME = "p1_code_v45_repeat.zip" if RELEASE=="v45" else f"p1_code_{RELEASE}.zip"
# ZIP clocks have two-second resolution. Fixed JST wall times keep rebuilds identical.
ZIP_TIME = {"v01": (2026, 12, 24, 0, 0, 0), "v02": (2026, 12, 24, 1, 48, 0),
            "v03": (2026, 12, 24, 2, 27, 0), "v04": (2026, 12, 24, 4, 0, 0),
            "v05": (2026, 12, 24, 12, 34, 0), "v06": (2026, 12, 24, 14, 0, 0),
            "v07": (2026, 12, 24, 17, 0, 0), "v08": (2026, 12, 24, 18, 0, 0),
            "v09": (2026, 12, 25, 12, 0, 0), "v10": (2026, 12, 26, 12, 0, 0),
            "v11": (2026, 12, 27, 12, 0, 0), "v12": (2026, 12, 28, 12, 0, 0),
            "v13": (2026, 12, 29, 12, 0, 0), "v14": (2026, 12, 30, 12, 0, 0),
            "v15": (2026, 12, 31, 12, 0, 0), "v16": (2027, 1, 1, 12, 0, 0),
            "v17": (2027, 1, 2, 12, 0, 0), "v18": (2027, 1, 3, 12, 0, 0),
            "v19": (2027, 1, 4, 12, 0, 0),
            "v20": (2027, 1, 5, 12, 0, 0),
            "v21": (2027, 1, 6, 12, 0, 0),
            "v22": (2027, 1, 7, 12, 0, 0),
            "v23": (2027, 1, 8, 12, 0, 0),
            "v24": (2027, 1, 9, 12, 0, 0),
            "v25": (2027, 1, 10, 12, 0, 0),
            "v26": (2027, 1, 11, 12, 0, 0),
            "v27": (2027, 1, 12, 12, 0, 0),
            "v28": (2027, 1, 13, 12, 0, 0),
            "v29": (2027, 1, 14, 12, 0, 0),
            "v30": (2027, 1, 15, 12, 0, 0),
            "v31": (2027, 1, 16, 12, 0, 0),
            "v32": (2027, 1, 17, 12, 0, 0), "v33": (2027, 1, 18, 12, 0, 0), "v34": (2027, 1, 19, 12, 0, 0), "v35": (2027, 1, 20, 12, 0, 0), "v36": (2027, 1, 21, 12, 0, 0), "v37": (2027, 1, 22, 12, 0, 0), "v38": (2027, 1, 23, 12, 0, 0), "v39": (2027, 1, 24, 12, 0, 0), "v40": (2027, 1, 25, 12, 0, 0), "v41": (2027, 1, 26, 12, 0, 0), "v42": (2027, 1, 27, 12, 0, 0), "v43": (2027, 1, 28, 12, 0, 0), "v44": (2027, 1, 29, 12, 0, 0), "v45": (2027, 1, 30, 12, 0, 0), "v46": (2027, 1, 31, 12, 0, 0), "v47": (2027, 2, 1, 12, 0, 0), "v48": (2027, 2, 2, 12, 0, 0), "v49": (2027, 2, 3, 12, 0, 0), "v50": (2027, 2, 4, 12, 0, 0), "v51": (2027, 2, 5, 12, 0, 0), "v52": (2027, 2, 6, 12, 0, 0), "v53": (2027, 2, 7, 12, 0, 0), "v54": (2027, 2, 8, 12, 0, 0), "v55": (2027, 2, 9, 12, 0, 0), "v57": (2027, 2, 11, 12, 0, 0), "v58": (2027, 2, 12, 12, 0, 0), "v59": (2027, 2, 13, 12, 0, 0), "v60": (2027, 2, 14, 12, 0, 0), "v61": (2027, 2, 15, 12, 0, 0), "v62": (2027, 2, 16, 12, 0, 0), "v63": (2027, 2, 17, 12, 0, 0), "v64": (2027, 2, 18, 12, 0, 0), "v65": (2027, 2, 19, 12, 0, 0), "v66": (2027, 2, 20, 12, 0, 0), "v67": (2027, 2, 21, 12, 0, 0),
            "v68": (2027, 2, 22, 12, 0, 0),
            "v69": (2027, 2, 23, 12, 0, 0),
            "v70": (2027, 2, 24, 12, 0, 0),
            "v71": (2027, 2, 25, 12, 0, 0)}
MODEL_TOOLS = ("tools/armTree.m", "tools/check_arm_model.m", "tools/film_move.m", "tools/film_recall.m", "tools/show_cell.m", "tools/film_warehouse.m", "tools/compare_two_arms.m", "tools/compare_islands.m", "tools/check_rack.m", "tools/film_islands.m", "tools/film_rack.m", "tools/check_film.m", "tools/rehearse_gate3.m", "tools/compare_flow.m", "tools/film_gate3.m", "tools/check_gate3_heavy.m", "tools/compare_heavy.m", "tools/compare_oversize.m", "tools/check_priority.m", "tools/compare_priority.m", "tools/check_cart.m", "tools/compare_cart.m", "tools/compare_changes.m", "tools/compare_faults.m", "tools/compare_battery.m", "tools/check_battery.m", "tools/compare_supply.m", "tools/compare_supply_small.m", "tools/check_supply.m", "tools/compare_stall.m", "tools/compare_gate4.m", "tools/film_gate4.m", "tools/compare_pallet_pilots.m", "tools/compare_flow_pilots.m", "tools/compare_execution.m", "tools/film_execution.m", "tools/compare_weak.m", "tools/reduce_weak.m", "tools/compare_statistics.m", "tools/make_figures.m", "tools/compare_ci.m", "tools/ci_stage.m", "tools/compare_release.m", "tools/film_walkthrough.m", "tools/film_demo_cell.m", "tools/film_demo_floor.m", "tools/compare_stress.m", "tools/compare_witness.m", "tools/compare_capacity.m", "tools/film_orbit.m", "tools/compare_orbit.m", "tools/profile_scene.m", "tools/compare_speed.m", "tools/scene_baseline.m", "tools/replay_scene_archive.m", "tools/compare_scene_options.m", "tools/compare_properties.m", "tools/compare_cart_scan.m", "tools/compare_ample.m", "tools/compare_pools.m", "tools/compare_free.m", "tools/compare_all_rules.m", "tools/ci_ample.m", "tools/ci_history.m", "tools/ci_smoke.m", "tools/compare_ready.m", "tools/ci_display.m", "tools/compare_pack_search.m")
FILES = (
    "START_HERE.m",
    "README.md",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "stage_versions.json",
    "src/+rap/codeVersion.m",
    "src/+rap/config.m",
    "src/+rap/candidates.m",
    "src/+rap/supportPolygon.m",
    "src/+rap/packPallet.m",
    "src/+rap/blockers.m",
    "src/+rap/erc.m",
    "src/+rap/planErc.m",
    "src/+rap/rankCandidates.m",
    "src/+rap/boxOrder.m",
    "src/+rap/methodConfigs.m",
    "src/+rap/runConfig.m",
    "src/+rap/smallExact.m",
    "src/+rap/compareSmall.m",
    "src/+rap/gateSettings.m",
    "src/+rap/pickPlan.m",
    "src/+rap/tuneSettings.m",
    "src/+rap/bootstrapMean.m",
    "src/+rap/tInterval.m",
    "src/+rap/comparePlans.m",
    "src/+rap/packOrder.m",
    "src/+rap/checkPlan.m",
    "src/+rap/stageRegistry.m",
    "src/+rap/stageS1.m",
    "src/+rap/stageS2.m",
    "src/+rap/probeS2.m",
    "src/+rap/stageS4.m",
    "src/+rap/stageS5.m",
    "src/+rap/stageS6.m",
    "src/+rap/routeLeg.m",
    "src/+rap/homeMove.m",
    "src/+rap/buildCell.m",
    "src/+rap/cellControl.m",
    "src/+rap/cellLoop.m",
    "src/+rap/cellReference.m",
    "src/+rap/cellReport.m",
    "src/+rap/cellTable.m",
    "src/+rap/cellTiming.m",
    "src/+rap/cellVacuum.m",
    "src/+rap/probeS8.m",
    "src/+rap/simCell.m",
    "src/+rap/stageS8.m",
    "src/+rap/stageS7.m",
    "src/+rap/probeS7.m",
    "src/+rap/recallScenario.m",
    "src/+rap/recallVerdict.m",
    "src/+rap/auditRecall.m",
    "src/+rap/probeS6.m",
    "src/+rap/checkpointRows.m",
    "src/+rap/gateOrders.m",
    "src/+rap/frozenSettings.m",
    FROZEN,
    "src/+rap/probeS4.m",
    "src/+rap/probeS5.m",
    "src/+rap/runSettings.m",
    "src/+rap/collectRuns.m",
    "src/+rap/tuningOrders.m",
    "src/+rap/assignRecall.m",
    "src/+rap/makeOrder.m",
    "src/+rap/defaultStage.m",
    "src/+rap/dispatchStage.m",
    "src/+rap/solverResult.m",
    "src/+rap/nextStates.m",
    "src/+rap/probeS1.m",
    "src/+rap/applyEvent.m",
    "src/+rap/armModel.m",
    "src/+rap/armForward.m",
    "src/+rap/armInverse.m",
    "src/+rap/armShapes.m",
    "src/+rap/armClearance.m",
    "src/+rap/drawCell.m",
    "src/+rap/recallStation.m",
    "src/+rap/cellBoxes.m",
    "src/+rap/graspCheck.m",
    "src/+rap/openSpots.m",
    "src/+rap/openCell.m",
    "src/+rap/arrangeBack.m",
    "src/+rap/stepRecall.m",
    "src/+rap/runRecall.m",
    "src/+rap/armPosture.m",
    "src/+rap/loadMargin.m",
    "src/+rap/poseGap.m",
    "src/+rap/lineLeg.m",
    "src/+rap/jointLeg.m",
    "src/+rap/planMove.m",
    "src/+rap/segmentBox.m",
    "src/+rap/segmentPair.m",
    "src/+rap/rectangleOverlap.m",
    "src/+rap/forceBalance.m",
    "src/+rap/palletIssues.m",
    "src/+rap/safetyGate.m",
    "src/+rap/makeLedger.m",
    "src/+rap/recallCounts.m",
    "src/+rap/recallTargets.m",
    "src/+rap/recallTasks.m",
    "src/+rap/sortEvents.m",
    "src/+rap/validateLedger.m",
    "src/+rap/StageStore.m",
    "src/+rap/runStage.m",
    "src/+rap/stageBudget.m",
    "src/+rap/stageFailure.m",
    "src/+rap/stageSummary.m",
    "src/+rap/stageTestReport.m",
    "src/+rap/parseMemory.m",
    "src/+rap/readMemory.m",
    "src/+rap/readTextFile.m",
    "src/+rap/validateBox.m",
    "src/+rap/validateEvent.m",
    "src/+rap/validateOrder.m",
    "src/+rap/loadBedBpp.m",
    "src/+rap/sampling.m",
    "src/+rap/seededOrder.m",
    "src/+rap/splitOrders.m",
    "src/+rap/applyWarehouse.m",
    "src/+rap/auditWarehouse.m",
    "src/+rap/chooseSlot.m",
    "src/+rap/decideWarehouse.m",
    "src/+rap/inboundSchedule.m",
    "src/+rap/inspectBox.m",
    "src/+rap/openWarehouse.m",
    "src/+rap/runWarehouse.m",
    "src/+rap/validateWarehouse.m",
    "src/+rap/warehouseEvent.m",
    "src/+rap/warehouseMap.m",
    "src/+rap/warehousePlan.m",
    "src/+rap/warehouseReport.m",
    "src/+rap/assignRobots.m",
    "src/+rap/auditTraffic.m",
    "src/+rap/planRoute.m",
    "src/+rap/robotTracks.m",
    "src/+rap/settleRoutes.m",
    "src/+rap/auditRecallFlow.m",
    "src/+rap/auditTwoArms.m",
    "src/+rap/sceneLayout.m",
    "src/+rap/warehouseScene.m",
    "src/+rap/auditIslands.m",
    "src/+rap/islandMap.m",
    "src/+rap/openIslands.m",
    "src/+rap/islandHandling.m",
    "src/+rap/islandDispatch.m",
    "src/+rap/islandBatch.m",
    "src/+rap/islandCheck.m",
    "src/+rap/auditRack.m",
    "src/+rap/rackGap.m",
    "src/+rap/rackInverse.m",
    "src/+rap/rackLeg.m",
    "src/+rap/rackLoad.m",
    "src/+rap/rackPath.m",
    "src/+rap/rackScene.m",
    "src/+rap/rackStation.m",
    "src/+rap/drawWarehouse.m",
    "src/+rap/beginTake.m",
    "src/+rap/bookArm.m",
    "src/+rap/decideArms.m",
    "src/+rap/reserveProblem.m",
    "src/+rap/splitPallet.m",
    "src/+rap/removePlanned.m",
    "src/+rap/flowCancel.m",
    "src/+rap/flowDeck.m",
    "src/+rap/flowPending.m",
    "src/+rap/flowRecord.m",
    "src/+rap/flowRemaining.m",
    "src/+rap/flowSeal.m",
    "src/+rap/flowState.m",
    "src/+rap/refitPallet.m",
    "src/+rap/warehouseArm.m",
    "tests/contractsTest.m",
    "tests/recoveryTest.m",
    "tests/dataTest.m",
    "tests/packingTest.m",
    "tests/ercTest.m",
    "tests/fixtures/erc_expected.json",
    "tests/methodsTest.m",
    "tests/fixtures/methods_expected.json",
    "tests/smallExactTest.m",
    "tests/fixtures/small_expected.json",
    "tests/compareTest.m",
    "tests/fixtures/compare_expected.json",
    "tests/stageRunTest.m",
    "tests/gateRunTest.m",
    "tests/recallTest.m",
    "tests/fixtures/recall_expected.json",
    "tests/safetyTest.m",
    "tests/armTest.m",
    "tests/moveTest.m",
    "tests/runTest.m",
    "tests/recallGateTest.m",
    "tests/newPalletTest.m",
    "tests/cellTest.m",
    "tests/warehouseTest.m",
    "tests/trafficTest.m",
    "tests/recallFlowTest.m",
    "tests/fixtures/recall_flow_expected.json",
    "tests/twoArmTest.m",
    "tests/fixtures/two_arm_expected.json",
    "tests/fixtures/two_arm_more.json",
    "tests/sceneTest.m",
    "tests/islandTest.m",
    "tests/rackTest.m",
    "tests/fixtures/rack_expected.json",
    "tests/fixtures/islands_expected.json",
    "tests/fixtures/islands_more.json",
    "tests/fixtures/two_arm_gaps.json",
    "tests/fixtures/scene_film.json",
    "tests/fixtures/scene_expected.json",
    "tests/fixtures/scene_more.json",
    "tests/fixtures/recall_flow_more.json",
    "tests/fixtures/traffic_expected.json",
    "tests/fixtures/warehouse_expected.json",
    "tests/fixtures/cell_expected.json",
    "tests/fixtures/new_pallet_expected.json",
    "tests/fixtures/audit_expected.json",
    "tests/fixtures/run_expected.json",
    "tests/fixtures/move_expected.json",
    "tests/fixtures/arm_expected.json",
    "tests/fixtures/arm_cell_expected.json",
    "tests/fixtures/safety_expected.json",
    "tests/fixtures/packing_expected.json",
    "tests/fixtures/plans_expected.json",
    "tests/fixtures/orders_small.json",
    "tests/fixtures/split_cases.json",
    "tests/fixtures/orders_expected.json",
    "tests/fixtures/transitions.json",
    "docs/data_model.md",
    "docs/review_v71.md",
    "docs/inbound_station_study.md",
    "docs/media/inbound_station.svg",
    "tests/fixtures/inbound_study.json",
    "docs/outbound_station_study.md",
    "docs/media/outbound_station.svg",
    "tests/fixtures/outbound_study.json",
    "docs/warehouse_recall.md",
    "docs/two_arms.md",
    "docs/warehouse_view.md",
    "docs/rack_islands.md",
    "docs/rack_arm.md",
    "docs/robot_traffic.md",
    "docs/warehouse_flow.md",
    "docs/cell_model.md",
    "docs/recall_gate.md",
    "docs/recall_run.md",
    "docs/motion_planning.md",
    "docs/arm_model.md",
    "docs/safety_gate.md",
    "docs/recall_model.md",
    "docs/limitations.md",
    "docs/computation_versions.md",
    "docs/genai/log.md",
    "tools/transitions.py",
    "tools/reference_orders.py",
    "tools/reference_packing.py",
    "tools/reference_erc.py",
    "tools/reference_methods.py",
    "tools/reference_small.py",
    "tools/reference_compare.py",
    "tools/verify_t1.py",
    "tools/package_t1.py",
    "tools/run_local.py",
    "tools/freeze_p1.py",
    "tools/gate_report.py",
    "tools/gate_reference.py",
    "tools/verify_gate.py",
    "tools/reference_recall.py",
    "tools/verify_recall.py",
    "tools/reference_safety.py",
    "tools/verify_safety.py",
    "tools/reference_arm.py",
    "tools/reference_move.py",
    "tools/verify_move.py",
    "tools/reference_run.py",
    "tools/verify_run.py",
    "tools/verify_gate2.py",
    "tools/cell_report.py",
    "tools/reference_cell.py",
    "tools/verify_cell.py",
    "tools/reference_warehouse.py",
    "tools/verify_warehouse.py",
    "tools/reference_traffic.py",
    "tools/verify_traffic.py",
    "tools/reference_recall_flow.py",
    "tools/verify_recall_flow.py",
    "tools/reference_two_arms.py",
    "tools/verify_two_arms.py",
    "tools/reference_scene.py",
    "tools/verify_scene.py",
    "tools/reference_islands.py",
    "tools/verify_islands.py",
    "tools/verify_rack.py",
    "tools/reference_rack.py",
    "tools/verify_new_pallet.py",
    "tools/reference_audit.py",
    "tools/fixture_check.py",
    "tools/verify_fixture_check.py",
    "tools/recall_report.py",
    "tools/verify_dependencies.py",
    "tools/verify_arm.py",
    "docs/decisions.md",
    "src/+rap/drawIslands.m",
    "src/+rap/sceneLine.m",
    "src/+rap/rackClip.m",
    "src/+rap/rackFrame.m",
    "src/+rap/drawRack.m",
    "tests/islandSceneTest.m",
    "tests/fixtures/island_scenes_1.json",
    "tests/fixtures/island_film.json",
    "tools/make_film_case.py",
    "tools/verify_island_scene.py",
    "tools/reference_rack_film.py",
    "src/+rap/checkSceneSamples.m",
    "src/+rap/auditIslandScene.m",
    "tests/fixtures/island_scenes_2.json",
    "tests/fixtures/rack_clip.json",
    "src/+rap/flowAttempts.m",
    "src/+rap/flowCase.m",
    "src/+rap/flowCondition.m",
    "src/+rap/flowCrosscheck.m",
    "src/+rap/flowDwell.m",
    "src/+rap/flowEvidence.m",
    "src/+rap/flowRecordArm.m",
    "src/+rap/flowScenario.m",
    "src/+rap/flowSelect.m",
    "src/+rap/flowVerdict.m",
    "src/+rap/probeS9.m",
    "src/+rap/stageS9.m",
    "tests/fixtures/flow_gate.json",
    "tests/flowGateTest.m",
    "tools/reference_flow_gate.py",
    "docs/flow_gate.md",
    "tools/verify_flow_gate.py",
    "tools/flow_report.py",
    "src/+rap/auditTopDown.m",
    "src/+rap/bigArm.m",
    "src/+rap/bigArmLoad.m",
    "src/+rap/flowRun.m",
    "src/+rap/heavyFill.m",
    "src/+rap/heavyMap.m",
    "src/+rap/heavySynthetic.m",
    "src/+rap/topDownArm.m",
    "tests/fixtures/heavy.json",
    "tests/heavyTest.m",
    "tools/heavy_report.py",
    "tools/reference_heavy.py",
    "tools/verify_heavy.py",
    "docs/heavy_zone.md",
    "src/+rap/auditOversize.m",
    "src/+rap/drawOversize.m",
    "src/+rap/oversizeCase.m",
    "src/+rap/oversizeCollect.m",
    "src/+rap/oversizeInput.m",
    "src/+rap/oversizeMap.m",
    "src/+rap/oversizeScene.m",
    "src/+rap/oversizeSeconds.m",
    "src/+rap/oversizeTravel.m",
    "src/+rap/runOversize.m",
    "tests/fixtures/oversize.json",
    "tests/oversizeTest.m",
    "tools/oversize_report.py",
    "tools/reference_oversize.py",
    "tools/verify_oversize.py",
    "docs/oversize_zone.md",
    "src/+rap/drawPriority.m",
    "src/+rap/priorityFill.m",
    "src/+rap/priorityForecast.m",
    "src/+rap/priorityOrder.m",
    "src/+rap/priorityScene.m",
    "src/+rap/prioritySetup.m",
    "src/+rap/priorityStep.m",
    "src/+rap/prioritySynthetic.m",
    "tests/fixtures/priority.json",
    "tests/priorityTest.m",
    "tools/priority_report.py",
    "tools/reference_priority.py",
    "tools/verify_priority.py",
    "docs/priority.md",
    "src/+rap/auditCart.m",
    "src/+rap/auditCartTraffic.m",
    "src/+rap/cartBook.m",
    "src/+rap/cartComplete.m",
    "src/+rap/cartReport.m",
    "src/+rap/cartReserve.m",
    "src/+rap/cartReset.m",
    "src/+rap/cartRoute.m",
    "src/+rap/cartScene.m",
    "src/+rap/cartStep.m",
    "src/+rap/cartSynthetic.m",
    "src/+rap/drawCart.m",
    "src/+rap/expressMap.m",
    "src/+rap/openCart.m",
    "tests/expressCartTest.m",
    "tests/fixtures/express_cart.json",
    "tools/cart_report.py",
    "tools/express_route.py",
    "tools/reference_cart.py",
    "tools/verify_cart.py",
    "docs/express_cart.md",
    "docs/order_change.md",
    "src/+rap/applyChange.m",
    "src/+rap/auditChange.m",
    "src/+rap/changeReport.m",
    "src/+rap/changeSynthetic.m",
    "src/+rap/openChanges.m",
    "src/+rap/returnContext.m",
    "src/+rap/syntheticInputs.m",
    "tests/fixtures/order_change.json",
    "tests/orderChangeTest.m",
    "tools/reference_changes.py",
    "tools/verify_changes.py",
    "docs/faults.md",
    "src/+rap/auditDeckGeometry.m",
    "src/+rap/auditFaultTime.m",
    "src/+rap/auditFaults.m",
    "src/+rap/drawFaults.m",
    "src/+rap/faultActions.m",
    "src/+rap/faultApproach.m",
    "src/+rap/faultCondition.m",
    "src/+rap/faultEvent.m",
    "src/+rap/faultInputs.m",
    "src/+rap/faultObserve.m",
    "src/+rap/faultPrune.m",
    "src/+rap/faultReport.m",
    "src/+rap/faultSplit.m",
    "src/+rap/offline.m",
    "src/+rap/openFaults.m",
    "tests/faultTest.m",
    "tests/fixtures/faults.json",
    "tools/fault_model.py",
    "tools/reference_faults.py",
    "tools/verify_faults.py",
    "docs/battery.md",
    "src/+rap/auditBattery.m",
    "src/+rap/batteryCancel.m",
    "src/+rap/batteryProfile.m",
    "src/+rap/batteryQueue.m",
    "src/+rap/batteryReport.m",
    "src/+rap/batteryReserve.m",
    "src/+rap/batteryTick.m",
    "src/+rap/drawBattery.m",
    "src/+rap/openBattery.m",
    "tests/batteryTest.m",
    "tests/fixtures/battery.json",
    "tools/battery_model.py",
    "tools/battery_report.py",
    "tools/reference_battery.py",
    "tools/verify_battery.py",
    "docs/supply_order.md",
    "src/+rap/auditSupply.m",
    "src/+rap/openSupply.m",
    "src/+rap/predictArrivals.m",
    "src/+rap/supplyChoice.m",
    "src/+rap/supplyFair.m",
    "src/+rap/supplyMetrics.m",
    "src/+rap/supplyOrders.m",
    "src/+rap/supplyRound.m",
    "src/+rap/supplyShapes.m",
    "src/+rap/supplySmall.m",
    "src/+rap/supplySnapshot.m",
    "src/+rap/supplyText.m",
    "tests/fixtures/supply.json",
    "tests/fixtures/supply_small.json",
    "tests/supplyTest.m",
    "tools/reference_supply.py",
    "tools/reference_supply_small.py",
    "tools/supply_model.py",
    "tools/supply_report.py",
    "tools/verify_supply.py",
    "docs/progress_argument.md",
    "src/+rap/exchangeFullFeeds.m",
    "src/+rap/opposingRoutes.m",
    "src/+rap/progressChecks.m",
    "src/+rap/progressReport.m",
    "src/+rap/stallCase.m",
    "tests/fixtures/stall.json",
    "tests/fixtures/stall_reduced.json",
    "tests/stallTest.m",
    "tools/audit_stall.py",
    "tools/reduce_stall.py",
    "tools/reference_stall.py",
    "tools/stall_cases.py",
    "tools/stall_hunt.py",
    "tools/stall_panel.py",
    "tools/stall_report.py",
    "tools/stall_search.py",
    "tools/verify_stall.py",
    "docs/exception_gate.md",
    "docs/options.md",
    "src/+rap/gate4Attempt.m",
    "src/+rap/gate4Diversion.m",
    "src/+rap/gate4Audit.m",
    "src/+rap/gate4Case.m",
    "src/+rap/gate4Equal.m",
    "src/+rap/gate4Hash.m",
    "src/+rap/gate4Help.m",
    "src/+rap/gate4Input.m",
    "src/+rap/gate4Jobs.m",
    "src/+rap/gate4Match.m",
    "src/+rap/gate4Media.m",
    "src/+rap/gate4Order.m",
    "src/+rap/gate4Scenario.m",
    "src/+rap/gate4Spec.m",
    "src/+rap/gate4Synthetic.m",
    "src/+rap/gate4Verdict.m",
    "src/+rap/gate4Window.m",
    "src/+rap/probeS10.m",
    "src/+rap/stageS10.m",
    "tests/fixtures/gate4.json",
    "tests/fixtures/gate4_b.json",
    "tests/fixtures/gate4_transfer.json",
    "tests/fixtures/gate4_brake.json",
    "tests/gate4Test.m",
    "tools/exception_report.py",
    "tools/gate4_audit.py",
    "tools/gate4_cases.py",
    "tools/reference_gate4.py",
    "tools/verify_gate4.py",
    "docs/experiments_cell.md",
    "src/+rap/assertFinalPermit.m",
    "src/+rap/auditBudget.m",
    "src/+rap/auditRepair.m",
    "src/+rap/budgetExperiment.m",
    "src/+rap/enumerateErc.m",
    "src/+rap/ercControl.m",
    "src/+rap/ercExperiment.m",
    "src/+rap/ercSample.m",
    "src/+rap/finalOrders.m",
    "src/+rap/palletExample.m",
    "src/+rap/pilotBoxes.m",
    "src/+rap/pilotDecks.m",
    "src/+rap/pilotOrder.m",
    "src/+rap/pilotPlan.m",
    "src/+rap/pilotStratum.m",
    "src/+rap/probeS11.m",
    "src/+rap/probeS12.m",
    "src/+rap/probeS13.m",
    "src/+rap/removalSurvey.m",
    "src/+rap/repairExample.m",
    "src/+rap/repairExperiment.m",
    "src/+rap/repairLedger.m",
    "src/+rap/repairMargin.m",
    "src/+rap/repairPlans.m",
    "src/+rap/repairRequests.m",
    "src/+rap/seededUniform.m",
    "src/+rap/stageS11.m",
    "src/+rap/stageS12.m",
    "src/+rap/stageS13.m",
    "tests/ercExperimentTest.m",
    "tests/finalLockTest.m",
    "tests/fixtures/pallet_pilots.json",
    "tests/fixtures/repair_pilots.json",
    "tests/repairTest.m",
    "tools/audit_pilots.py",
    "tools/pallet_report.py",
    "tools/reference_pallet.py",
    "tools/reference_repair.py",
    "tools/verify_pilots.py",
    "docs/experiments_flow.md",
    "src/+rap/auditJitter.m",
    "src/+rap/flowExperiment.m",
    "src/+rap/flowObservation.m",
    "src/+rap/flowPilotArm.m",
    "src/+rap/flowPilotCosts.m",
    "src/+rap/flowPilotInput.m",
    "src/+rap/flowPilotPlan.m",
    "src/+rap/flowPilotProbe.m",
    "src/+rap/flowPilotSpec.m",
    "src/+rap/flowPilotSummary.m",
    "src/+rap/flowPilotTargets.m",
    "src/+rap/flowPilotTrace.m",
    "src/+rap/jitterStep.m",
    "src/+rap/pilotRisk.m",
    "src/+rap/probeS14.m",
    "src/+rap/probeS15.m",
    "src/+rap/probeS16.m",
    "src/+rap/stageS14.m",
    "src/+rap/stageS15.m",
    "src/+rap/stageS16.m",
    "src/+rap/stressLevels.m",
    "tests/fixtures/flow_pilots.json",
    "tests/fixtures/jitter.json",
    "tests/flowExperimentTest.m",
    "tests/jitterTest.m",
    "tools/flow_pilot_audit.py",
    "tools/flow_pilot_report.py",
    "tools/reference_flow_experiments.py",
    "tools/reference_jitter.py",
    "tools/service_delays.py",
    "tools/verify_flow_pilots.py",
    "docs/warehouse_flow.svg",
    "docs/warehouse_model.md",
    "src/+rap/auditExecutionOrder.m",
    "src/+rap/auditWarehouseRun.m",
    "src/+rap/buildWarehouseModel.m",
    "src/+rap/compareWarehouseTrace.m",
    "src/+rap/executionCycles.m",
    "src/+rap/executionGrants.m",
    "src/+rap/executionHash.m",
    "src/+rap/executionOrder.m",
    "src/+rap/executionPoses.m",
    "src/+rap/executionProgram.m",
    "src/+rap/executionSource.m",
    "src/+rap/probeS17.m",
    "src/+rap/simWarehouse.m",
    "src/+rap/stageS17.m",
    "src/+rap/stationStep.m",
    "src/+rap/vehicleClearance.m",
    "src/+rap/vehicleProfile.m",
    "src/+rap/vehicleStep.m",
    "src/+rap/vehicleTiming.m",
    "src/+rap/warehouseInput.m",
    "src/+rap/warehouseLoop.m",
    "src/+rap/warehousePermit.m",
    "src/+rap/warehouseSample.m",
    "tests/executionOrderTest.m",
    "tests/fixtures/warehouse_timing.json",
    "tests/warehouseSmokeTest.m",
    "tools/reference_execution.py",
    "tools/verify_execution.py",
    "tools/warehouse_model_report.py",
    "docs/genai/ai_scenarios.json",
    "docs/genai/weak_spots.md",
    "docs/genai/random_scenarios.json",
    "docs/genai/rule_scenarios.json",
    "docs/genai/scenario_schema.json",
    "docs/weak_spots.md",
    "src/+rap/probeS18.m",
    "src/+rap/readScenario.m",
    "src/+rap/scenarioControl.m",
    "src/+rap/scenarioPanel.m",
    "src/+rap/stageS18.m",
    "src/+rap/validateScenario.m",
    "src/+rap/weakCase.m",
    "src/+rap/weakChildren.m",
    "src/+rap/weakFamilies.m",
    "src/+rap/weakFreeze.m",
    "src/+rap/weakGrade.m",
    "src/+rap/weakInput.m",
    "src/+rap/weakMetrics.m",
    "src/+rap/weakReduce.m",
    "src/+rap/weakRoster.m",
    "src/+rap/weakRun.m",
    "tests/fixtures/weak_spots.json",
    "tests/fixtures/e6_minimized.json",
    "tools/weak_reductions.py",
    "tests/weakSpotTest.m",
    "tools/reference_scenarios.py",
    "tools/reference_weak_spots.py",
    "tools/verify_weak_spots.py",
    "tools/weak_spot_report.py",
    "config/analysis_plan.json",
    "docs/analysis_plan.md",
    "src/+rap/FigurePage.m",
    "src/+rap/analysisPlan.m",
    "src/+rap/claimAnalysisOutput.m",
    "src/+rap/drawFigure.m",
    "src/+rap/figureControls.m",
    "src/+rap/figureRaster.m",
    "src/+rap/figureSamples.m",
    "src/+rap/figureSources.m",
    "src/+rap/intervalCase.m",
    "src/+rap/pairedSummary.m",
    "src/+rap/writeFigureData.m",
    "tests/fixtures/figure_numbers.json",
    "tests/fixtures/statistics.json",
    "tests/fixtures/analysis_undecided.json",
    "tests/statisticsTest.m",
    "tools/figure_report.py",
    "tools/interval_report.py",
    "tools/make_tables.py",
    "tools/reference_figures.py",
    "tools/reference_statistics.py",
    "tools/verify_statistics.py",
    "ci/benchmarks.json",
    "ci/gate4_distances.json",
    "ci/experiments.yml",
    "ci/gate1.yml",
    "ci/gate2.yml",
    "ci/gate3-4.yml",
    "ci/matlab-smoke.yml",
    "ci/python-checks.yml",
    "docs/ci_plan.md",
    "src/+rap/ciPartition.m",
    "src/+rap/ciRoster.m",
    "src/+rap/ciSelection.m",
    "tests/ciTest.m",
    "tests/fixtures/ci.json",
    "tools/ci_inputs.py",
    "tools/ci_job.py",
    "tools/ci_diagnostics.py",
    "tools/ci_reports.py",
    "tools/ci_workflows.py",
    "tools/compare_platforms.py",
    "tools/reference_ci.py",
    "tools/rehearse_ci.py",
    "tools/replay_cell_ci.py",
    "tools/scan_release.py",
    "tools/verify_ci.py",
    "tools/verify_gate2_ci.py",
    "docs/api/ab.md",
    "docs/api/cd.md",
    "docs/api/efgh.md",
    "docs/api/ijklmnop.md",
    "docs/api/index.md",
    "docs/api/qrs.md",
    "docs/api/tuvwxyz.md",
    "docs/handoff_v34_onward.md",
    "docs/history/index.md",
    "docs/index.md",
    "docs/media/cell.svg",
    "docs/media/warehouse.svg",
    "docs/pilot_checks.md",
    "docs/quality.md",
    "docs/third_party.md",
    "docs/walkthrough.md",
    "examples/demo_bargain.m",
    "examples/demo_cell.m",
    "examples/demo_pallet.m",
    "examples/demo_warehouse.m",
    "examples/rap_help.m",
    "gsc2026.prj",
    "resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/7PxaIehtEVHzJryONiMOcK8UbVsd.xml",
    "resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/7PxaIehtEVHzJryONiMOcK8UbVsp.xml",
    "resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/mafrskTU6u1ue_SBFGUgJZJRyKsd.xml",
    "resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/mafrskTU6u1ue_SBFGUgJZJRyKsp.xml",
    "resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/zIy6NPp8sLUMxb5rr1fpU8ixoDkd.xml",
    "resources/project/EEtUlUb-dLAdf0KpMVivaUlztwA/zIy6NPp8sLUMxb5rr1fpU8ixoDkp.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/2kj09UetkV_lru3gvSPXnY6-nM4d.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/2kj09UetkV_lru3gvSPXnY6-nM4p.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/KKyDJtbdIBOlaeHmIZd5VX6vqx8d.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/KKyDJtbdIBOlaeHmIZd5VX6vqx8p.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/QWNDYJD5mGW1bWYvPx9DtKnxzw4d.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/QWNDYJD5mGW1bWYvPx9DtKnxzw4p.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/R1RggVhA72agIvELiuhWPRS8F0Id.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/R1RggVhA72agIvELiuhWPRS8F0Ip.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/aEHSZBIY-yve10yGis12Zr5DLZod.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/aEHSZBIY-yve10yGis12Zr5DLZop.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/j4xwF_j8iFTVayUMfxLgMnTbencd.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/j4xwF_j8iFTVayUMfxLgMnTbencp.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/r8LR4nLmg9ai3oHrW1r_-KocQzkd.xml",
    "resources/project/NjSPEMsIuLUyIpr2u1Js5bVPsOs/r8LR4nLmg9ai3oHrW1r_-KocQzkp.xml",
    "resources/project/OfxnnyUcu5GSELEDRUyOXcMZW0c/0svTqDZyxKsHr8tr9l_5tqIMcqwd.xml",
    "resources/project/OfxnnyUcu5GSELEDRUyOXcMZW0c/0svTqDZyxKsHr8tr9l_5tqIMcqwp.xml",
    "resources/project/Project.xml",
    "resources/project/R6m7AxFfSX7StHtVJ9WG44h96GM/vH6_y7kgT4t7f1SDCWtzaJXb8W4d.xml",
    "resources/project/R6m7AxFfSX7StHtVJ9WG44h96GM/vH6_y7kgT4t7f1SDCWtzaJXb8W4p.xml",
    "resources/project/Wn5Z3vbmXlwGCAQi9rziwRAwzRg/Ux8E6Q5CWbw0nH74Ie586OweJ4kd.xml",
    "resources/project/Wn5Z3vbmXlwGCAQi9rziwRAwzRg/Ux8E6Q5CWbw0nH74Ie586OweJ4kp.xml",
    "resources/project/fjRQtWiSIy7hIlj-Kmk87M7s21k/NjSPEMsIuLUyIpr2u1Js5bVPsOsd.xml",
    "resources/project/fjRQtWiSIy7hIlj-Kmk87M7s21k/NjSPEMsIuLUyIpr2u1Js5bVPsOsp.xml",
    "resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/OfxnnyUcu5GSELEDRUyOXcMZW0cd.xml",
    "resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/OfxnnyUcu5GSELEDRUyOXcMZW0cp.xml",
    "resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/R6m7AxFfSX7StHtVJ9WG44h96GMd.xml",
    "resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/R6m7AxFfSX7StHtVJ9WG44h96GMp.xml",
    "resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/Wn5Z3vbmXlwGCAQi9rziwRAwzRgd.xml",
    "resources/project/qaw0eS1zuuY1ar9TdPn1GMfrjbQ/Wn5Z3vbmXlwGCAQi9rziwRAwzRgp.xml",
    "resources/project/root/EEtUlUb-dLAdf0KpMVivaUlztwAp.xml",
    "resources/project/root/GiiBklLgTxteCEmomM8RCvWT0nQd.xml",
    "resources/project/root/GiiBklLgTxteCEmomM8RCvWT0nQp.xml",
    "resources/project/root/fjRQtWiSIy7hIlj-Kmk87M7s21kp.xml",
    "resources/project/root/qaw0eS1zuuY1ar9TdPn1GMfrjbQp.xml",
    "resources/project/rootp.xml",
    "src/+rap/demoAisle.m",
    "src/+rap/demoAudit.m",
    "src/+rap/demoClock.m",
    "src/+rap/demoFolder.m",
    "src/+rap/demoTravel.m",
    "src/+rap/demoWarehouse.m",
    "src/+rap/drawWalkthrough.m",
    "tests/fixtures/walkthrough.json",
    "tests/fixtures/walkthrough_b20.json",
    "tests/releaseTest.m",
    "tools/reference_release.py",
    "tools/release_report.py",
    "tools/release_sources.py",
    "tools/verify_release.py",
    "tests/fixtures/stress.json",
    "tests/fixtures/stress_reduced.json",
    "tests/stressTest.m",
    "tools/reference_stress.py",
    "tools/stress_batch.py",
    "tools/stress_cases.py",
    "tools/stress_report.py",
    "tools/stress_witness.py",
    "tools/verify_stress.py",
    "docs/capacity_pilot.md",
    "docs/genai/log_2.md",
    "src/+rap/capacityDesign.m",
    "src/+rap/capacityTrial.m",
    "tests/capacityTest.m",
    "tests/fixtures/capacity.json",
    "tests/fixtures/capacity_trace.json",
    "tools/capacity_audit.py",
    "tools/capacity_plot.py",
    "tools/capacity_report.py",
    "tools/reference_capacity.py",
    "tools/verify_capacity.py",
    "docs/warehouse_orbit.md",
    "src/+rap/drawOrbit.m",
    "src/+rap/orbitClock.m",
    "src/+rap/orbitFleet.m",
    "src/+rap/orbitFrame.m",
    "src/+rap/orbitPlan.m",
    "tests/fixtures/orbit.json",
    "tests/fixtures/orbit_frame.json",
    "tests/orbitTest.m",
    "tools/orbit_report.py",
    "tools/reference_orbit.py",
    "tools/verify_orbit.py",
    "docs/scene_profile.md",
    "tests/fixtures/speed.json",
    "tests/speedTest.m",
    "tools/reference_speed.py",
    "tools/verify_speed.py",
    "docs/warehouse_properties.md",
    "src/+rap/propertyPair.m",
    "tests/fixtures/properties.json",
    "tests/fixtures/property_totals.json",
    "tests/propertyTest.m",
    "tools/reference_properties.py",
    "tools/verify_properties.py",
    "tests/cartScanTest.m",
    "tests/fixtures/cart_scan.json",
    "tools/reference_cart_scan.py",
    "tools/verify_cart_scan.py",
    "tests/fairBaselineTest.m",
    "tests/fixtures/ample_storage.json",
    "tools/ample_report.py",
    "tools/reference_ample.py",
    "tools/verify_fair_baselines.py",
    "src/+rap/auditPoolBudget.m",
    "src/+rap/auditPools.m",
    "src/+rap/poolChoices.m",
    "tests/fixtures/pool_choices.json",
    "tests/poolChoiceTest.m",
    "tools/pool_report.py",
    "tools/archived_prefix.py",
    "tools/reference_pools.py",
    "tools/verify_pools.py",
    "src/+rap/auditFree.m",
    "src/+rap/rebuildFree.m",
    "src/+rap/repairBound.m",
    "src/+rap/repairPanel.m",
    "tests/fixtures/rebuild_free.json",
    "tests/freeRebuildTest.m",
    "tools/audit_free.py",
    "tools/free_report.py",
    "tools/reference_free.py",
    "tools/repair_stops.py",
    "tools/verify_free.py",
    "src/+rap/allRules.m",
    "src/+rap/auditAllRules.m",
    "tests/allRulesTest.m",
    "tests/fixtures/all_rules.json",
    "tools/audit_all_rules.py",
    "tools/reference_all_rules.py",
    "tools/all_rules_report.py",
    "tools/verify_all_rules.py",
    "src/+rap/ciSmoke.m",
    "src/+rap/ciSmokeStage.m",
    "tests/ciSmokeTest.m",
    "tests/fixtures/ci_smoke.json",
    "tools/ci_windows.py",
    "tools/ci_history.py",
    "tools/ci_pilots.py",
    "tools/reference_ready.py",
    "tools/verify_ready.py",
    "ci/selection.json",
    "src/+rap/packSearch.m",
    "src/+rap/probeS19.m",
    "src/+rap/searchExperiment.m",
    "src/+rap/searchGroups.m",
    "src/+rap/searchMove.m",
    "src/+rap/stageS19.m",
    "tests/fixtures/pack_search.json",
    "tests/packSearchTest.m",
    "tools/audit_pack_search.py",
    "tools/reference_pack_search.py",
    "tools/search_report.py",
    "tools/verify_pack_search.py",
    *MODEL_TOOLS,
    "tools/windows_job.py",
    "tools/check_windows_job.py",
)


def read_member(member):
    path = ROOT / member
    if path.resolve(strict=True) != path or path.stat().st_size > 128 * 1024:
        raise ValueError(f"Refusing redirected or oversized member {member}")
    content = path.read_bytes()
    if b"\r" in content:
        raise ValueError(f"Carriage return in {member}. Use LF line endings.")
    if not content.decode("utf-8").strip() or b"\0" in content:
        raise ValueError(f"Not a nonempty UTF-8 source file: {member}")
    return content


FRAMEWORK_FILES = tuple(sorted((
    "START_HERE.m", "src/+rap/StageStore.m", "src/+rap/runStage.m",
    "src/+rap/dispatchStage.m", "src/+rap/defaultStage.m", "src/+rap/stageBudget.m",
    "src/+rap/stageFailure.m", "src/+rap/stageSummary.m", "src/+rap/stageTestReport.m",
)))
LABEL_FILES = {"src/+rap/codeVersion.m", "src/+rap/stageRegistry.m"}
STAGE_FIELDS = {"name", "jobs", "optionalProbes", "sessionSeconds", "reserveSeconds",
                "stageSeconds", "probe"}


EXAMPLE_FILES = ("examples/demo_pallet.m", "examples/demo_warehouse.m", "examples/demo_bargain.m",
                 "examples/demo_cell.m", "examples/rap_help.m")


def missing_source_files():
    sources = {p.relative_to(ROOT).as_posix()
               for p in (ROOT / "src").rglob("*.m") if p.is_file()}
    sources.update(p.relative_to(ROOT).as_posix()
                   for p in (ROOT / "tests").rglob("*") if p.is_file())
    sources.update(p.relative_to(ROOT).as_posix()
                   for p in (ROOT / "examples").rglob("*.m") if p.is_file())
    return sorted(sources.difference(FILES))


def source_layout_errors():
    allowed_source = r"src/\+rap/[A-Za-z]\w*\.m"
    invalid = {p.relative_to(ROOT).as_posix()
               for p in (ROOT / "src").rglob("*") if p.is_file()
               and not re.fullmatch(allowed_source, p.relative_to(ROOT).as_posix(), re.ASCII)}
    invalid.update(p for p in FILES if p.lower().endswith(".m") and p not in MODEL_TOOLS and p not in EXAMPLE_FILES
                   and not re.fullmatch(
        rf"START_HERE\.m|{allowed_source}|tests/[A-Za-z]\w*\.m", p, re.ASCII))
    return [f"C1: file location not allowed: {p}" for p in sorted(invalid)]


def approval_errors(member,text):
    """Pin both guard and call site. A removed or reordered check invalidates the release."""
    guards = {
        "src/+rap/finalOrders.m": "c1bd5828523c80ed7b134738348e6f7a889c5451ca7b155e9d5b72bf272f868f",
        "src/+rap/assertFinalPermit.m": "4ac209251bc060e94f335fb49408c63d95b58aa4a48ac6889d321af4d11b89bf"
}
    if member in guards and hashlib.sha256(text.encode("utf-8")).hexdigest()!=guards[member]:
        return [f"{member}: final approval check changed"]
    return []


def sampling_errors():
    """Pin each authorized reader and prohibit direct data access elsewhere."""
    errors = []
    readers = ("src/+rap/probeS2.m", "src/+rap/tuningOrders.m", "src/+rap/gateOrders.m", "src/+rap/finalOrders.m")
    for member in FILES:
        if not member.endswith(".m") or not (ROOT / member).is_file():
            continue
        text = read_member(member).decode("utf-8")
        if member.startswith("src/"):
            for hit in re.finditer(r"\b(?:rand|randn|randi|randperm|rng|RandStream)\b", text, re.I):
                errors.append(f"{member}: forbidden random function {hit[0]}")
        errors.extend(approval_errors(member,text))
        if member!="src/+rap/finalOrders.m" and member!="tests/finalLockTest.m" and re.search(r"\bfinalOrders\b",text,re.I):
            errors.append(f"{member}: forbidden final reader call")
        if member not in readers and ("bed-bpp_v1" in text.lower() or "p1_data" in text.lower()):
            errors.append(f"{member}: dataset name outside probeS2, tuningOrders, gateOrders or approved finalOrders")
        for name in ("loadBedBpp", "splitOrders"):
            if member not in (f"src/+rap/{name}.m", "tests/dataTest.m", *readers):
                if re.search(rf"\b{name}\b", text, re.I):
                    errors.append(f"{member}: forbidden reference to {name}")
        if member == "src/+rap/tuningOrders.m":
            errors.extend(tuning_source_errors(text))
        elif member not in ("src/+rap/probeS4.m", "src/+rap/probeS5.m", "tools/rehearse_gate3.m", "tools/check_gate3_heavy.m",
                           "tools/check_priority.m", "tools/check_cart.m", "tools/check_battery.m",
                           "tools/check_supply.m", "tools/compare_stall.m", "tools/compare_gate4.m") and re.search(
                r"\btuningOrders\b", text, re.I):
            errors.append(f"{member}: forbidden tuning reader call")
        if member == "src/+rap/gateOrders.m":
            errors.extend(gate_source_errors(text))
        elif member not in ("src/+rap/probeS6.m", "src/+rap/probeS7.m", "src/+rap/probeS8.m",
                            "src/+rap/probeS9.m", "src/+rap/probeS10.m", "tools/check_gate3_heavy.m") and re.search(r"\bgateOrders\b", text, re.I):
            errors.append(f"{member}: forbidden gate reader call")
        if member == "src/+rap/probeS2.m":
            errors.extend(probe_output_errors(text))
    return errors


def tuning_source_errors(text):
    code = mask_matlab(text)
    errors = []
    if re.search(r"\b(?:gate1|final)\b", text, re.I) or re.findall(
            r"\bgroups\s*\.\s*(\w+)", code) != ["tuning"]:
        errors.append("tuningOrders: only the tuning group is permitted")
    for required in ("rap.loadBedBpp(file,78279099)", "rap.splitOrders(data)",
                     "rap.makeOrder(compact,tuning.orderId(k),tuning.shuffledIndex(k),0.03)"):
        if code.count(required) != 1:
            errors.append("tuningOrders: unexpected read, split, rank or recall rate")
    # Pin the complete reviewed reader as well, including path and cache handling.
    if hashlib.sha256(text.encode()).hexdigest() != "478c49e4c40588756d5bd52de1b3b464af38274f31ccaba5f55a9032a312a360":
        errors.append("tuningOrders: reader changed, review data access before updating its digest")
    return errors


def gate_source_errors(text):
    code = mask_matlab(text)
    errors = []
    if re.search(r"\b(?:tuning|final)\b", text, re.I) or re.findall(
            r"\bgroups\s*\.\s*(\w+)", code) != ["gate1"]:
        errors.append("gateOrders: only the gate group is permitted")
    for required in ("rap.loadBedBpp(file,78279099)", "rap.splitOrders(data)",
                     "rap.makeOrder(compact,gate.orderId(k),gate.shuffledIndex(k),0.03)"):
        if code.count(required) != 1:
            errors.append("gateOrders: unexpected read, split, rank or recall rate")
    # Pin the complete reviewed reader as well, including path and cache handling.
    if hashlib.sha256(text.encode()).hexdigest() != "756737a19b00516a2d15ddfca8b0c97a5396954e333641e01036e70dbed7eb73":
        errors.append("gateOrders: reader changed, review data access before updating its digest")
    return errors


def probe_output_errors(text):
    """Check the restricted S2 data flow in the source before packaging."""
    code = mask_matlab(text)
    errors = []
    # Only this projection may reference the held-out group. The record builder
    # must be called from the helper receiving the two development vectors.
    projection = r"\bdetails\.finalIds\s*=\s*groups\.final\.orderId\s*;"
    other, count = re.subn(projection, "", code)
    calls = re.findall(r"\brap\s*\.\s*makeOrder\s*\(([^;]*)\)\s*;", code)
    if (count != 1 or re.search(r"\.\s*final\b", other, re.I)
            or not re.search(r"\bids\s*=\s*\[groups\.tuning\.orderId;\s*groups\.gate1\.orderId\];", code)
            or not re.search(r"\branks\s*=\s*\[groups\.tuning\.shuffledIndex;\s*groups\.gate1\.shuffledIndex\];", code)
            or len(calls) != 2 or any(re.sub(r"\s", "", c) != "orders,ids(i),ranks(i),0.03" for c in calls)):
        errors.append("probeS2: unsafe final group access or unexpected order construction")
    allowed = set("""readSeconds orderCount boxCount articleCount dimensionCount
        minBoxCount maxBoxCount rollcontainerCount euroPalletCount eligibleCount uniqueCount
        uniqueIds tuningIds gate1Ids finalIds checkedOrders checkedBoxes maxMeanError
        highRiskCounts highRiskSequenceSums""".split())
    written = set(re.findall(r"\bdetails\s*\.\s*(\w+)(?:\([^)]*\))?\s*=(?!=)", code))
    # Only aggregate reductions may read these arrays in an exported assignment.
    reduced = re.sub(r"numel\((?:orders\.articles|order\.boxes)\)|"
                     r"size\(unique\(orders\.dimensionsMm,'_+'\),1\)", "scalar", code)
    if (written != allowed or re.search(r"\bdetails\s*\.\s*\(", code)
            or re.search(r"\bdetails\s*=(?!=)(?!\s*details\s*;)", code)
            or re.search(r"\bdetails\.\w+\s*=\s*(?:orders|order|repeated|groups|ids|ranks)\s*;", code)
            or re.search(r"\bdetails\.\w+[^;=]*=[^;]*\.(?:boxes|dimensionsMm|weightKg|articles|articleIndex)\b", reduced)):
        errors.append("probeS2: unexpected result field or box payload")
    return errors


def mask_matlab(source):
    """Mask comments and literal contents, preserving offsets and physical lines."""
    result, depth = [], 0
    for line in source.splitlines(keepends=True):
        marker = line.strip()
        if marker == "%{":
            depth += 1
        if depth:
            result.append("".join("\n" if ch == "\n" else " " for ch in line))
            if marker == "%}":
                depth -= 1
            continue
        masked, i = list(line), 0
        while i < len(line):
            ch = line[i]
            if ch == "%" or line.startswith("...", i):
                continuation = ch != "%"
                for j in range(i, len(line)):
                    if continuation or line[j] != "\n":
                        masked[j] = " "
                break
            if ch == "'" and i and (line[i-1].isalnum() or line[i-1] in "_)]}.'"):
                i += 1
                continue
            if ch in ("'", '"'):
                quote = ch
                i += 1
                while i < len(line):
                    if line[i] == quote:
                        if line[i+1:i+2] == quote:
                            masked[i:i+2] = ["_", "_"]
                            i += 2
                            continue
                        break
                    if line[i] != "\n":
                        masked[i] = "_"
                    i += 1
            i += 1
        result.append("".join(masked))
    return "".join(result)


FLAG = re.compile(r"[\[\](){}]|\.\s*(fragile|uprightOnly|valuable)\b")


def flag_concatenations(source):
    code, stack, hits = mask_matlab(source), [], []
    for match in FLAG.finditer(code):
        token = match[0]
        if match[1]:
            if stack and stack[-1][1]:
                hits.append((source.count("\n", 0, match.start()) + 1, match[1]))
        elif token == "[":
            stack.append((token, True))
        elif token == "{":
            stack.append((token, False))
        elif token == "(":
            before = code[max(0, match.start() - 80):match.start()]
            if not stack or stack[-1][0] != "[":
                before = before.rstrip()
            if re.search(r"(?<![\w.])(?:vertcat|horzcat|cat)$", before):
                joins = True
            elif re.search(r"[\w)\]}'.]$", before):
                joins = False
            else:
                joins = bool(stack and stack[-1][1])
            stack.append((token, joins))
        elif stack:
            stack.pop()
    return hits


@lru_cache(maxsize=1024)
def _flag_hits(source):
    # Cache only pure text analysis. Any byte change gives a new key.
    return tuple(flag_concatenations(source))


def flag_concatenation_errors():
    return [f"C2: {member}:{line}: direct concatenation of {field}"
            for member in FILES if member.lower().endswith(".m") and (ROOT / member).is_file()
            for line, field in _flag_hits(read_member(member).decode("utf-8"))]


NON_ENGLISH = re.compile(
    r"[\u2e80-\u9fff\uf900-\ufaff\ufe30-\ufe4f\uff00-\uffef"
    r"\U0001aff0-\U0001b16f\U00020000-\U0003ffff]")


def documentation_errors():
    errors = []
    for member in FILES:
        if member.lower().endswith(".md") and (ROOT / member).is_file():
            text = read_member(member).decode("utf-8")
            match = NON_ENGLISH.search(text)
            if match:
                line = text.count("\n", 0, match.start()) + 1
                errors.append(f"C3: {member}:{line}: Chinese or Japanese character")
    return errors


def stage_digest(files, revision=None, *, reader=None):
    """Hash length-prefixed revision, paths and exact file bytes in manifest order."""
    digest = hashlib.sha256()

    def add(part):
        digest.update(len(part).to_bytes(8, "big"))
        digest.update(part)

    if revision is not None:
        if type(revision) is not int or revision < 1:
            raise ValueError("revision must be a positive integer")
        add(b"revision")
        add(str(revision).encode("ascii"))
    for member in files:
        add(member.encode("utf-8"))
        add((reader or read_member)(member))
    return digest.hexdigest()


def computation_files():
    return sorted(p for p in FILES if (p.endswith(".m") or p.startswith("tests/") or p in (FROZEN,"config/analysis_plan.json"))
                  and p not in LABEL_FILES and p not in MODEL_TOOLS)


def load_manifest():
    manifest = json.loads(read_member("stage_versions.json"))
    errors = []
    if not isinstance(manifest, dict) or set(manifest) != {"framework", "stages"}:
        raise ValueError("Expected framework and stages in stage_versions.json")
    stages, framework = manifest["stages"], manifest["framework"]
    if not isinstance(stages, dict) or not stages or next(iter(stages)) != "S1":
        errors.append("stages: S1 must be registered first")
    if not isinstance(framework, dict):
        errors.append("framework: expected an object")
    specs = [("framework", framework, {"version", "sha256", "files"})]
    if isinstance(stages, dict):
        specs.extend((name, spec, {"revision", "computeVersion", "sha256", "files"})
                     for name, spec in stages.items())
    for name, spec, keys in specs:
        if "revision" in keys and not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", name):
            errors.append(f"{name}: invalid stage name")
        if not isinstance(spec, dict) or set(spec) != keys:
            errors.append(f"{name}: expected keys {sorted(keys)}")
            continue
        files = spec["files"]
        if (not isinstance(files, list) or not all(isinstance(p, str) for p in files)
                or files != sorted(set(files))):
            errors.append(f"{name}: files must be sorted unique paths")
        elif any(p not in FILES for p in files):
            errors.extend(f"{name}: file not in release allowlist: {p}"
                          for p in files if p not in FILES)
        for key in keys - {"files", "revision"}:
            if not isinstance(spec[key], str):
                errors.append(f"{name}: {key} must be text")
        if "revision" in keys and (type(spec["revision"]) is not int or spec["revision"] < 1):
            errors.append(f"{name}: revision must be a positive integer")
    if errors:
        raise ValueError("\n".join(errors))
    return manifest


def computed_versions(manifest=None, *, reader=None):
    """Calculate expected labels without requiring the stored labels to be current."""
    if manifest is None:
        manifest = load_manifest()
    framework = stage_digest(manifest["framework"]["files"],reader=reader)
    result = {"framework": {"version": "f" + framework[:16], "sha256": framework},
              "stages": {}}
    for name, spec in manifest["stages"].items():
        digest = stage_digest(spec["files"], spec["revision"],reader=reader)
        result["stages"][name] = {"computeVersion": "c" + digest[:16], "sha256": digest}
    return result


def code_version_text(manifest):
    return ("function [value,versions,framework] = codeVersion()\n"
            "%CODEVERSION Release and computation labels only. Keep all logic in hashed files.\n"
            f'value = "{RELEASE}";\n'
            + "".join(f'versions.{n} = "{s["computeVersion"]}";\n'
                      for n, s in manifest["stages"].items())
            + f'framework = "{manifest["framework"]["version"]}";\nend\n')


def stage_registry_text(manifest):
    names = list(manifest["stages"])
    return ("function c = stageRegistry()\n"
            "%STAGEREGISTRY Registered stages in execution order; labels only.\n"
            "[c.codeVersion,versions] = rap.codeVersion();\n"
            + "c.stages = [" + ",".join(f"rap.stage{n}()" for n in names) + "];\n"
            + "".join(f"c.stages({i}).computeVersion = versions.{n};\n"
                      for i, n in enumerate(names, 1))
            + "c.s1Jobs = c.stages(1).jobs;\nend\n")


def dependency_errors(name, spec, *, reader=None):
    """Conservative static closure: literal rap references only, no dynamic dispatch."""
    errors, seen = [], set()
    entry = f"src/+rap/stage{name}.m"
    pending = [entry]
    excluded = set(FRAMEWORK_FILES) | LABEL_FILES
    while pending:
        member = pending.pop()
        if member in seen or member in excluded:
            continue
        seen.add(member)
        if member not in FILES or not (ROOT / member).is_file():
            errors.append(f"{name}: missing or case-mismatched dependency {member}")
            continue
        text = (reader or read_member)(member).decode("utf-8")
        if re.search(r"\bimport\s+rap\b|\b(?:str2func|feval|eval|evalc|evalin)\b", text):
            errors.append(f"{name}: dynamic dependency in {member}")
        pending.extend(f"src/+rap/{ref}.m" for ref in
                       re.findall(r"\brap\s*\.\s*(\w+)", text))
    if name == "S8":
        for f in ("tests/fixtures/cell_expected.json", "tests/fixtures/new_pallet_expected.json"):
            if f not in spec["files"]:
                errors.append(f"S8: missing synthetic input {f}")
    if name in ("S6", "S7", "S8", "S9", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17", "S18", "S19") and FROZEN not in spec["files"]:
        errors.append(f"{name}: frozen settings omitted")
    if name == "S18":
        seen.update("docs/genai/"+p+".json" for p in
                    ("scenario_schema","ai_scenarios","random_scenarios","rule_scenarios"))
    for member in sorted(seen - set(spec["files"])):
        errors.append(f"{name}: dependency omitted: {member}")
    for member in spec["files"]:
        if member in excluded:
            errors.append(f"{name}: framework or label dependency forbidden: {member}")
        elif member.endswith(".m") and member not in seen:
            errors.append(f"{name}: unreachable computation dependency: {member}")
    return errors


def stage_versions():
    # Give the dependency scanner and every stage hash the same verified bytes.
    # Never carry a path lookup into a later validation or package build.
    snapshot = {}

    def checked(name):
        if name not in snapshot:
            snapshot[name] = read_member(name)
        return snapshot[name]

    manifest = load_manifest()
    errors = [f"Source missing from release allowlist: {p}" for p in missing_source_files()]
    errors.extend(source_layout_errors())
    errors.extend(sampling_errors())
    errors.extend(flag_concatenation_errors())
    errors.extend(documentation_errors())
    if "S6" in manifest["stages"] and hashlib.sha256(read_member(FROZEN)).hexdigest() != FROZEN_SHA:
        errors.append("S6: frozen settings differ from the approved selection")
    if manifest["framework"]["files"] != list(FRAMEWORK_FILES):
        errors.append("framework: incomplete or unordered dependency list")
    registered = {f"src/+rap/stage{n}.m" for n in manifest["stages"]}
    for member in FILES:
        if (re.fullmatch(r"src/\+rap/stage[A-Z]\w*\.m", member)
                and member not in registered and member not in FRAMEWORK_FILES
                and member not in LABEL_FILES):
            errors.append(f"Unregistered stage file: {member}")
    for name, spec in manifest["stages"].items():
        member = f"src/+rap/stage{name}.m"
        if member not in FILES or not (ROOT / member).is_file():
            errors.append(f"{name}: missing stage settings {member}")
        else:
            text = read_member(member).decode("utf-8")
            fields = re.findall(r"(?m)^stage\.(\w+)\s*=", text)
            if set(fields) != STAGE_FIELDS or len(fields) != len(STAGE_FIELDS):
                errors.append(f"{name}: {member} must define exactly seven stage fields")
            if not re.search(rf'^stage\.name = "{name}";$', text, re.M):
                errors.append(f"{name}: name mismatch in {member}")
        if name == "S1":
            if spec["files"] != computation_files():
                errors.append("S1: incomplete or unordered dependency list")
        else:
            errors.extend(dependency_errors(name, spec, reader=checked))
    try:
        expected = computed_versions(manifest,reader=checked)
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
        expected = None
    if expected is not None:
        for name, spec in manifest["stages"].items():
            correct = expected["stages"][name]
            if any(spec[key] != value for key, value in correct.items()):
                errors.append(f'{name}: dependencies changed. Bump computeVersion to '
                              f'{correct["computeVersion"]} (SHA-256 {correct["sha256"]}).')
        correct = expected["framework"]
        if any(manifest["framework"][key] != value for key, value in correct.items()):
            errors.append(f'framework: dependencies changed. Bump version to '
                          f'{correct["version"]} (SHA-256 {correct["sha256"]}).')
    for member, text in (("src/+rap/codeVersion.m", code_version_text(manifest)),
                         ("src/+rap/stageRegistry.m", stage_registry_text(manifest))):
        if read_member(member).decode("utf-8") != text:
            errors.append(f"Unexpected content in {member}")
    for name, raw in snapshot.items():
        if read_member(name)!=raw:
            errors.append(f"Source changed during verification: {name}")
    if errors:
        raise ValueError("\n".join(errors))
    return {k: v["computeVersion"] for k, v in manifest["stages"].items()}


def build_bytes():
    stage_versions()
    missing = missing_source_files()
    if missing:
        raise ValueError(f"Source files missing from the release allowlist: {missing}")
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name in FILES:
            item = zipfile.ZipInfo(name, ZIP_TIME[RELEASE])
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(item, read_member(name), compress_type=zipfile.ZIP_DEFLATED)
    return stream.getvalue()


def verify(payload):
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        if tuple(z.namelist()) != FILES or z.testzip() is not None:
            raise ValueError("Archive manifest or CRC mismatch")
        for member in FILES:
            if z.read(member) != read_member(member):
                raise ValueError(f"Source differs for {member}")


def main():
    binary = build_bytes()
    verify(binary)
    destination = ROOT / "dist" / NAME
    destination.parent.mkdir(exist_ok=True)
    if destination.parent.resolve() != ROOT / "dist":
        raise ValueError("Unexpected dist path")
    if destination.exists():
        if destination.read_bytes() != binary:
            raise FileExistsError("Retain the previous release and bump the version.")
    else:
        with destination.open("xb") as f:
            f.write(binary)
    saved = destination.read_bytes()
    verify(saved)
    print(f"{destination} | {len(FILES)} members | {len(saved)} bytes")
    print("SHA-256", hashlib.sha256(saved).hexdigest())
    print("CRC and per-file source comparison passed. MATLAB not executed.")


if __name__ == "__main__":
    main()
