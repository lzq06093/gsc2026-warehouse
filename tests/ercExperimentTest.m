classdef ercExperimentTest < matlab.unittest.TestCase
    properties
        Witness
    end
    methods (TestClassSetup)
        function examples(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
            tc.Witness = jsondecode(fileread(fullfile(root,'tests','fixtures','pallet_pilots.json')));
        end
    end
    methods (Test)
        function stream(tc)
            tc.verifyEqual(rap.seededUniform(8,1),tc.Witness.uniform(1,:).');
            tc.verifyEqual(rap.seededUniform(8,202746),tc.Witness.uniform(2,:).');
            tc.verifyEqual(rap.seededUniform(8,4294944442),tc.Witness.uniform(3,:).');
            tc.verifySize(rap.seededUniform(0,1),[0 1]);
        end

        function exhaustive(tc)
            D = logical([0 1;0 0]);
            tc.verifyEqual(rap.enumerateErc(D,[0.1;0.2]),0.08,'AbsTol',1e-14);
            tc.verifyEqual(rap.erc(D,[0.1;0.2]),0.08,'AbsTol',1e-14);
            tc.verifyEqual(smallEnumeration(tc.Witness.exact),5);
        end

        function batch(tc)
            rows = paired();
            tc.verifyEqual(rows(:,4),ones(4,1));
            tc.verifyEqual(rows(:,17:21),zeros(4,5));
            tc.verifyGreaterThan(rows(:,9),zeros(4,1));
            tc.verifyEqual(rows(:,22),-rows(:,6));
            tc.verifyEqual(rows(:,23),-rows(:,16));
        end

        function allBudgets(tc)
            tc.verifyEqual(compare(tc.Witness.controls),5);
            tc.verifyEqual(rap.pilotStratum(0.42781458333333333),1);
            tc.verifyEqual(rap.pilotStratum(0.4507847222222222),2);
            tc.verifyEqual(rap.pilotStratum(0.4507847222222223),3);
        end

        function damaged(tc)
            x = tc.Witness.controls(1);
            b = x.budget;
            b.selection(1,6) = b.selection(1,6)+1;
            tc.verifyError(@() rap.auditBudget(b),'rap:PilotBudget');
            b = x.budget;
            b.selection(11,10) = 0;
            tc.verifyError(@() rap.auditBudget(b),'rap:PilotBudget');
            b = x.budget;
            b.front(1,4) = b.front(1,4)+1;
            tc.verifyError(@() rap.auditBudget(b),'rap:PilotBudget');
            b = x.budget;
            b.fill(1,4) = 1.1;
            tc.verifyError(@() rap.auditBudget(b),'rap:PilotBudget');
        end
    end
end

function n = smallEnumeration(rows)
for n = 1:size(rows,1)
    assert(all(abs(rows(n,:)-rap.ercControl(rows(n,1)))<1e-12));
end
end

function rows = paired()
order = rap.pilotBoxes([300 200 150 6 1;300 200 150 7 1],1);
rows = rap.ercSample(order,1,[1 0 0 0 300 200 150 0;2 0 0 150 300 200 150 0],1,1000);
end

function n = compare(items)
for n = 1:numel(items)
    x = items(n);
    d = rap.palletExample(x.boxes,x.index);
    assert(x.column==d.column && all(abs(x.observed-d.observed)<=1e-12,'all'));
    for key = ["raw" "selection" "front" "fill" "density" "stratum"]
        assert(isequal(size(x.budget.(key)),size(d.budget.(key))) && ...
            all(abs(x.budget.(key)-d.budget.(key))<=1e-12,'all'));
    end
    rap.auditBudget(d.budget);
end
end
