classdef flowExperimentTest < matlab.unittest.TestCase
    properties
        Example
    end
    methods (TestClassSetup)
        function controls(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
            path = fullfile(root,'tests','fixtures','flow_pilots.json');
            tc.Example = jsondecode(fileread(path));
        end
    end
    methods (Test)
        function stages(tc)
            tc.verifyEqual(numel(rap.stageS14().jobs),360);
            tc.verifyEqual(numel(rap.stageS15().jobs),280);
            tc.verifyEqual(numel(rap.stageS16().jobs),10);
            tc.verifyError(@() rap.stageS14("final"),'rap:FinalLocked');
            tc.verifyError(@() rap.stageS15("gate"),'rap:FinalLocked');
            tc.verifyError(@() rap.stageS16("final"),'rap:FinalLocked');
            tc.verifyError(@() rap.flowPilotSpec("S14",361),'rap:FlowPilot');
        end

        function settings(tc)
            tc.verifyEqual(collect("S14",[1 5 6 9 12 360]),tc.Example.e3);
            tc.verifyEqual(collect("S15",1:28),tc.Example.e5);
            tc.verifyEqual(rap.stressLevels(),tc.Example.levels);
        end

        function score(tc)
            a = rows();
            e = rap.flowPilotSummary("S14",a,[],[]);
            tc.verifyEqual(e.name,"twowayMinusFixedSealS");
            tc.verifyEqual([e.differenceS e.versusOnewayS],[-5 3]);
            a(1).status = "error";
            tc.verifyEmpty(rap.flowPilotSummary("S14",a,[],[]).differenceS);
            a(1).status = "ok";
            a(2).metrics.trueErc = 9;
            tc.verifyError(@() rap.flowPilotSummary("S14",a,[],[]),'rap:PilotPair');
            a = rows();
            a(3).inputSha = "different";
            tc.verifyError(@() rap.flowPilotSummary("S14",a,[],[]),'rap:PilotPair');
        end

        function exchanges(tc)
            a = rap.pilotBoxes(repmat([300 200 150 4 1],10,1),1);
            [estimated,pairs] = rap.pilotRisk(a.boxes,50,2027470100,1);
            tc.verifyEqual(pairs,reshape(tc.Example.swaps,1,[]));
            tc.verifyEqual(nnz([estimated.isHighRisk]~=[a.boxes.isHighRisk]),2);
            tc.verifyEqual(sort([estimated.recallProbability]),sort([a.boxes.recallProbability]));
            tc.verifyEqual(rap.pilotRisk(a.boxes,0,2027470100,1),a.boxes);
        end

        function perturbations(tc)
            tc.verifyTrue(checkAll());
        end

        function locations(tc)
            o = study();
            [in,opts,meta] = rap.flowPilotInput(rap.flowPilotSpec("S16",1),o);
            [a,d,w] = rap.flowObservation(in,opts,meta);
            tc.verifyEqual(a.status,"ok");
            tc.verifyEqual(d.events(:),string(tc.Example.controls(:)));
            tc.verifyEqual(rap.flowPilotTargets(rap.flowDwell(w,0),w.owner,meta.control(end)),tc.Example.target);
        end

        function noReplacement(tc)
            spans = [ones(7,1) (1:7).' (0:10:60).' (4:10:64).'];
            p = rap.flowPilotTargets(spans,1,1);
            tc.verifyEqual(p(1:7,6),(2:10:62).');
            tc.verifyEqual(p(8:end,3),zeros(14,1));
            spans(7,4) = 63;
            tc.verifyEqual(rap.flowPilotTargets(spans,1,1),[p(:,1:2) zeros(21,6)]);
        end

        function frozenPlan(tc)
            group = study();
            tc.verifyEqual(rap.flowPilotPlan(group(1)),rap.warehousePlan(group(1)));
            group(1).boxes(1).widthMm = 380;
            tc.verifyEqual(rap.flowPilotPlan(group(1)),rap.warehousePlan(group(1)));
        end
    end
end

function x = collect(stage,set)
x = zeros(numel(set),10);
for j = 1:numel(set)
    x(j,:) = rap.flowPilotSpec(stage,set(j));
end
end

function r = rows()
r = repmat(struct('inputSha',"same",'method',"fixed",'status',"ok",'metrics', ...
    struct('initial',2,'trueErc',0.5,'layoutSha',"same",'sealS',100)),1,3);
r(2).method = "oneway";
r(3).method = "twoway";
r(2).metrics.sealS = 92;
r(3).metrics.sealS = 95;
end

function o = study()
for j = 1:5
    o(j) = rap.pilotBoxes([repmat([590 390],5,1) (170:174).' 3*ones(5,1) ones(5,1)],j);
end
end

function ok = checkAll()
o = study();
for k = 1:28
    v = rap.flowPilotSpec("S15",k);
    [in,x,info] = rap.flowPilotInput(v,o);
    W = rap.openWarehouse(rap.warehouseMap("islands"),in,x);
    switch v(8)
        case 1
            assert(numel(info.truth)==numel(W.ids));
        case {2 3}
            if v(9)
                n = [1 2 1];
                assert(numel(x.outages)==n(v(9)));
            end
        case 4
            assert(nnz([in.class]=="urgent")==v(9));
        case 5
            if v(9)
                assert(numel(x.closures)==1+(v(9)==3));
            end
        case 6
            values = [100 60 40 20];
            assert(all(W.map.battery.start==W.map.battery.capacity*values(v(9)+1)/100));
        case 7
            count = [0 1 1 3];
            assert(numel(x.recalls)==count(v(9)+1));
    end
end
ok = true;
end
