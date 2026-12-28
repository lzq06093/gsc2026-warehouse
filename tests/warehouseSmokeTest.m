classdef warehouseSmokeTest < matlab.unittest.TestCase
    % A single one-carton block wiring smoke test in S1. S17 runs the comparisons.
    methods (Test)
        function oneCartonSimulink(tc)
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(fileparts(mfilename('fullpath'))),'src')));
            g = rap.executionOrder(rap.warehouseInput("s01"));
            z = rap.executionProgram(g,1,false);
            target = tempname;
            [trace,model] = rap.simWarehouse(z,target);
            tc.verifyEqual(model.systems,11);
            tc.verifyEqual(model.blocks,48);
            tc.verifyEqual(model.signals,46);
            tc.verifyLessThanOrEqual(rap.compareWarehouseTrace(trace,rap.warehouseLoop(z),z.timing),1e-9);
        end
    end
end
