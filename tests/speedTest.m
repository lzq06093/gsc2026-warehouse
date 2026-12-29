classdef speedTest < matlab.unittest.TestCase
    % Replay-only tests. No wall-clock threshold is part of S1.
    properties
        A
        B
        C
        D
        Marks
    end
    methods (TestClassSetup)
        function setup(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(here));
            v = jsondecode(fileread(fullfile(here,'fixtures','speed.json')));
            tc.Marks = v.cases;
            tc.A = sample(here,"islands_expected",1);
            tc.B = sample(here,"islands_more",1);
            tc.C = sample(here,"islands_expected",2);
            tc.D = sample(here,"islands_expected",4);
        end
    end
    methods (Test)
        function changeWithinGap(tc)
            tc.verifyEqual(marks(tc.A,tc.Marks(1).marks),tc.Marks(1).marks);
            s = rap.warehouseScene(tc.A,1179:1181);
            tc.verifyEqual(s(1).boxes,s(3).boxes);
            tc.verifyEqual([s(1).robots{1,2} s(3).robots{1,2}],[1 3]);
        end

        function holdAndRecovery(tc)
            tc.verifyEqual(marks(tc.B,tc.Marks(2).marks),tc.Marks(2).marks);
            s = rap.warehouseScene(tc.B,233:235);
            tc.verifyEqual(s(1).boxes,["X01-001" "X01-P01"]);
            tc.verifyEqual(s(3).boxes,["X01-001" "HOLD"]);
            tc.verifyEqual(s(3).pallets,{"X01-P01" "HOLD" 1});
        end

        function fullSlotIdentity(tc)
            s = rap.warehouseScene(tc.C,[257 258 259 374 475 476]);
            v = vertcat(s.counts);
            tc.verifyEqual(v(:,5:7),[1 0 0;0 1 0;0 1 0;0 2 0;0 2 0;0 0 2]);
            tc.verifyEqual(s(3).boxes,["X01-001" "K1-01-1"]);
            tc.verifyEqual(sum(v,2),3*ones(6,1));
        end

        function dispatchAndEnd(tc)
            s = rap.warehouseScene(tc.C,[1260 1799 1800]);
            tc.verifyEqual(s(2).pallets,{"X01-P01" "TRUCK" 1});
            tc.verifyEmpty(s(3).pallets);
            tc.verifyEqual(s(3).counts,[0 0 0 0 0 0 0 0 0 1 1 0 1]);
            tc.verifyEqual(size(s(3).boxes),[2 2]);
        end

        function fetchAndSplit(tc)
            s = rap.warehouseScene(tc.D,[601 602 661 662 745 746 747]);
            tc.verifyEqual([s(1).pallets{1,2} s(2).pallets{1,2} s(3).pallets{1,2} s(4).pallets{1,2}], ...
                ["OUT" "MOVE" "MOVE" "A1"]);
            tc.verifyEqual(s(5).pallets,{"X01-P01" "A1" 5});
            tc.verifyEqual(s(6).pallets,{"X01-P01" "MOVE" 3;"X01-P02" "MOVE" 2});
            tc.verifyEqual(s(6).boxes,s(7).boxes);
        end

        function independentCursors(tc)
            % Deliberately isolate each stream for this replay probe only.
            w = tc.D;
            w.log([w.log.timeS]==602) = [];
            s = rap.warehouseScene(w,[601 602]);
            tc.verifyEqual(s(1).pallets{1,2},"OUT");
            tc.verifyEqual(s(2).pallets{1,2},"MOVE");
            w = tc.D;
            w.deckLog([w.deckLog.why]=="extra").timeS = 747;
            s = rap.warehouseScene(w,[746 747]);
            tc.verifyEqual(size(s(1).pallets,1),1);
            tc.verifyEqual(s(2).pallets{2,3},2);
        end

        function sparseAndDense(tc)
            all = rap.warehouseScene(tc.C,0:tc.C.timeS);
            t = [0 4 117 175 251 258 435 475 476 479 511 533 1200 1800];
            tc.verifyEqual(jsonencode(rap.warehouseScene(tc.C,t)),jsonencode(all(t+1)));
            tc.verifyEqual(rap.warehouseScene(tc.C,475),all(476));
            tc.verifyEqual(rap.warehouseScene(tc.C,0),all(1));
        end

        function localLifetime(tc)
            a = rap.warehouseScene(tc.A,[1179 1180]);
            b = rap.warehouseScene(tc.C,[1179 1180]);
            tc.verifyNotEqual(a(2).boxes,b(2).boxes);
            a(1).boxes(1,1) = "bad";
            a(1).counts(4) = 50;
            tc.verifyEqual(a(2).boxes(1,1),"X01-001");
            tc.verifyEqual(rap.warehouseScene(tc.A,1180),a(2));
        end
    end
end

function W = sample(here,file,k)
source = jsondecode(fileread(fullfile(here,'fixtures',file+".json")));
if iscell(source.cases)
    row = source.cases{k};
else
    row = source.cases(k);
end
[in,opts] = twoArmTest.decodeCase(row);
W = rap.runWarehouse(rap.warehouseMap("islands"),in,opts);
end

function out = marks(w,expected)
s = rap.warehouseScene(w,expected(:,1).');
out = zeros(numel(s),7);
for k = 1:numel(s)
    v = s(k);
    assert(sum(v.counts)==1 && nnz(v.counts)==1);
    out(k,:) = [v.timeS find(v.counts) v.robots{1,1:2} v.robots{1,4} numel(v.pending) size(v.pallets,1)];
end
end
