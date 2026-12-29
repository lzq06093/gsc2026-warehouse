classdef ciTest < matlab.unittest.TestCase
    % Independently locked rosters and damaged worker partitions.
    methods (TestClassSetup)
        function prepare(tc)
            root = fileparts(fileparts(mfilename('fullpath')));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(root,'src')));
        end
    end
    methods (Test)
        function ordinary(tc)
            [one,g] = rap.ciPartition(7,1,1,false);
            [a,b] = rap.ciPartition(7,3,1,false);
            tc.verifyEqual(one,1:7);
            tc.verifyEmpty(g);
            tc.verifyEqual(a,[1 4 7]);
            tc.verifyEmpty(b);
            tc.verifyEqual(rap.ciPartition(7,3,2,false),[2 5]);
            tc.verifyEqual(rap.ciPartition(7,3,3,false),[3 6]);
        end
        function terminal(tc)
            [a,g] = rap.ciPartition(8,3,2,true);
            [x,y] = rap.ciPartition(8,1,1,true);
            tc.verifyEqual(a,[2 5]);
            tc.verifyEqual(g,8);
            tc.verifyEqual(x,1:8);
            tc.verifyEmpty(y);
            tc.verifyEqual(rap.ciPartition(257,256,256,true),256);
            tc.verifyEqual(rap.ciPartition(2,2,1,false),1);
        end
        function invalid(tc)
            tc.verifyError(@()rap.ciPartition(1,1,1,true),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(2,2,1,true),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(9,3,0,false),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(9,3,4,false),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(9,0,1,false),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(258,257,1,false),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(9.5,3,2,false),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(8,3,2,1),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(inf,1,1,true),'rap:CiPartition');
            tc.verifyError(@()rap.ciPartition(8,NaN,1,false),'rap:CiPartition');
        end
        function merge(tc)
            names = ["a" "b" "c" "d" "e" "f" "g" "gate"];
            v = {["a" "d" "g"],["b" "e"],["c" "f"]};
            tc.verifyEqual(rap.ciRoster(names,v,[3 2 2],3,true),names);
            tc.verifyEqual(rap.ciRoster(names(1:7),v,[3 2 2],3,false),names(1:7));
            tc.verifyEqual(rap.ciRoster(names,{names},8,1,true),names);
        end
        function altered(tc)
            names = ["a" "b" "c" "gate"];
            tc.verifyError(@()rap.ciRoster(names,{["a" "c"],"b"},[2 2],2,true),'rap:CiRoster');
            tc.verifyError(@()rap.ciRoster(names,{["c" "a"],"b"},[2 1],2,true),'rap:CiRoster');
            tc.verifyError(@()rap.ciRoster(names,{["a" "c"],"a"},[2 1],2,true),'rap:CiRoster');
            tc.verifyError(@()rap.ciRoster(names,{"b",["a" "c"]},[1 2],2,true),'rap:CiRoster');
            tc.verifyError(@()rap.ciRoster(names,{["a" "c"]},2,2,true),'rap:CiRoster');
            tc.verifyError(@()rap.ciRoster(names,{["a" "c"],["b" "gate"]},[2 2],2,true),'rap:CiRoster');
            tc.verifyError(@()rap.ciRoster(["a" "a"],{"a","a"},[1 1],2,false),'rap:CiRoster');
        end
        function workerSelection(tc)
            request = struct('stage',"S9",'all',["f01" "f02" "f03" "gate"],'selected',["f01" "f03"], ...
                'parts',2,'part',1,'preloaded',0,'hasVerdict',true);
            tc.verifyEqual(rap.ciSelection(request),["f01" "f03"]);
            request.part = 0;
            request.preloaded = 3;
            request.selected = request.all;
            tc.verifyEqual(rap.ciSelection(request),request.all);
            request.preloaded = 2;
            tc.verifyError(@()rap.ciSelection(request),'rap:CiSelection');
        end
        function wrongWorker(tc)
            request = struct('stage',"S10",'all',["a" "b" "c" "gate"],'selected',["a" "b"], ...
                'parts',2,'part',1,'preloaded',0,'hasVerdict',true);
            tc.verifyError(@()rap.ciSelection(request),'rap:CiSelection');
            request.selected = ["a" "c"];
            request.preloaded = 2;
            tc.verifyError(@()rap.ciSelection(request),'rap:CiSelection');
            request.preloaded = 0;
            request.hasVerdict = false;
            tc.verifyError(@()rap.ciSelection(request),'rap:CiSelection');
            request.stage = "S19";
            tc.verifyError(@()rap.ciSelection(request),'rap:CiSelection');
        end
        function lockedExamples(tc)
            root = fileparts(mfilename('fullpath'));
            examples = jsondecode(fileread(fullfile(root,'fixtures','ci.json'),Encoding="UTF-8"));
            tc.verifyEqual(numel(examples),10);
            tc.verifyTrue(sameParts(examples));
        end
    end
end

function ok = sameParts(examples)
ok = true;
for x = examples.'
    [v,g] = rap.ciPartition(x.count,x.parts,x.part,x.verdict);
    ok = ok && isequal(v(:),x.indices(:)) && isequal(g(:),x.terminal(:));
end
end
