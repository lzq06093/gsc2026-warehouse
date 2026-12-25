classdef dataTest < matlab.unittest.TestCase
    % Synthetic inputs only. Run this suite in S1.
    properties
        Folder
        Fixtures
        Expected
    end

    methods (TestClassSetup)
        function loadReference(tc)
            here = fileparts(mfilename('fullpath'));
            tc.applyFixture(matlab.unittest.fixtures.PathFixture(fullfile(fileparts(here),'src')));
            tc.Fixtures = fullfile(here,'fixtures');
            tc.Expected = jsondecode(fileread(fullfile(tc.Fixtures,'orders_expected.json'),Encoding="UTF-8"));
        end
    end

    methods (TestMethodSetup)
        function ownTemporaryFolder(tc)
            fixture = tc.applyFixture(matlab.unittest.fixtures.TemporaryFolderFixture());
            tc.Folder = fixture.Folder;
        end
    end

    methods (Test)
        function allCompactColumnsMatchReference(tc)
            file = fullfile(tc.Fixtures,'orders_small.json');
            info = dir(file);
            actual = rap.loadBedBpp(file,info.bytes);
            ref = tc.Expected.small;
            tc.verifyEqual(sort(fieldnames(actual)),sort(fieldnames(ref)));
            tc.verifyEqual(actual.orderId,string(ref.orderId(:)));
            tc.verifyEqual(actual.destination,string(ref.destination(:)));
            tc.verifyEqual(actual.boxCount,ref.boxCount(:));
            tc.verifyEqual(actual.firstBox,ref.firstBox(:));
            tc.verifyEqual(actual.articles,string(ref.articles(:)));
            tc.verifyEqual(actual.articleIndex,ref.articleIndex(:));
            tc.verifyEqual(actual.dimensionsMm,ref.dimensionsMm);
            tc.verifyEqual(actual.weightKg,ref.weightKg(:));
        end

        function missingInput(tc)
            file = fullfile(tc.Folder,'absent.json');
            tc.verifyError(@() rap.loadBedBpp(file),'rap:DataFile');
        end

        function wrongByteCount(tc)
            file = fullfile(tc.Fixtures,'orders_small.json');
            info = dir(file);
            tc.verifyError(@() rap.loadBedBpp(file,info.bytes+1),'rap:DataFile');
        end

        function missingBoxField(tc)
            file = writeInput(tc,strrep(oneOrder(),'"article"','"other"'));
            tc.verifyError(@() rap.loadBedBpp(file),'rap:DataFormat');
            message = diagnostic(@() rap.loadBedBpp(file));
            tc.verifyTrue(contains(message,"90000007"));
            tc.verifyTrue(contains(message,"key 1"));
        end

        function invalidNumbers(tc)
            a = writeInput(tc,strrep(oneOrder(),'220','-220'),'negative');
            b = writeInput(tc,strrep(oneOrder(),'7.5','0'),'zero');
            c = writeInput(tc,strrep(oneOrder(),'7.5','true'),'logical');
            d = writeInput(tc,strrep(oneOrder(),'7.5','[7.5]'),'array');
            e = writeInput(tc,strrep(oneOrder(),'7.5','"7.5"'),'text');
            tc.verifyError(@() rap.loadBedBpp(a),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(b),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(c),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(d),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(e),'rap:DataFormat');
        end

        function invalidText(tc)
            a = writeInput(tc,strrep(oneOrder(),'sample-one','   '),'article');
            b = writeInput(tc,strrep(oneOrder(),'euro-pallet',' '),'target');
            c = writeInput(tc,strrep(oneOrder(),'"sample-one"','42'),'number');
            tc.verifyError(@() rap.loadBedBpp(a),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(b),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(c),'rap:DataFormat');
        end

        function missingSequenceNumber(tc)
            text = strrep(oneOrder(),'"1":','"2":');
            file = writeInput(tc,strrep(text,'"sequence":1','"sequence":2'));
            tc.verifyError(@() rap.loadBedBpp(file),'rap:DataFormat');
        end

        function keyAndSequenceDisagree(tc)
            file = writeInput(tc,strrep(oneOrder(),'"1":','"2":'));
            tc.verifyError(@() rap.loadBedBpp(file),'rap:DataFormat');
            tc.verifyTrue(contains(diagnostic(@() rap.loadBedBpp(file)),"key 2"));
        end

        function invalidOrderIdAndKeyAliases(tc)
            a = writeInput(tc,strrep(oneOrder(),'90000007','9000007'),'short');
            b = writeInput(tc,strrep(oneOrder(),'90000007','x90000007'),'alias');
            c = writeInput(tc,strrep(oneOrder(),'"1":','"x1":'),'box');
            d = writeInput(tc,strrep(oneOrder(),'90000007','9000000A'),'letter');
            tc.verifyError(@() rap.loadBedBpp(a),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(b),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(c),'rap:DataFormat');
            tc.verifyError(@() rap.loadBedBpp(d),'rap:DataFormat');
        end

        function singleOrderAndBox(tc)
            file = writeInput(tc,oneOrder());
            value = rap.loadBedBpp(file);
            tc.verifyEqual(value.orderId,"90000007");
            tc.verifyEqual(value.destination,"euro-pallet");
            tc.verifyEqual(value.firstBox,1);
            tc.verifyEqual(value.boxCount,1);
            tc.verifyEqual(value.dimensionsMm,[220 470 300]);
            tc.verifyEqual(value.weightKg,7.5);
            tc.verifyEqual(value.articles,"sample-one");
            tc.verifyEqual(value.articleIndex,1);
        end

        function shuffleReferenceVectors(tc)
            a = rap.seededOrder(10,20261230);
            b = rap.seededOrder(10,1);
            tc.verifyEqual(a,[1 6 4 8 2 10 5 3 9 7]);
            tc.verifyEqual(b,[4 2 5 6 8 9 3 7 10 1]);
            tc.verifyEqual(a,reshape(tc.Expected.shuffle.primary,1,[]));
            tc.verifyEqual(b,reshape(tc.Expected.shuffle.alternate,1,[]));
            tc.verifyEqual(rap.seededOrder(1,4294944442),1);
        end

        function invalidShuffleInputs(tc)
            tc.verifyError(@() rap.seededOrder(0,1),'MATLAB:notGreaterEqual');
            tc.verifyError(@() rap.seededOrder(1000001,1),'MATLAB:notLessEqual');
            tc.verifyError(@() rap.seededOrder(1.5,1),'MATLAB:expectedInteger');
            tc.verifyError(@() rap.seededOrder(3,0),'MATLAB:notGreaterEqual');
            tc.verifyError(@() rap.seededOrder(3,4294944443),'MATLAB:notLessEqual');
            tc.verifyError(@() rap.seededOrder(3,1.5),'MATLAB:expectedInteger');
            tc.verifyError(@() rap.seededOrder(3,NaN),'MATLAB:expectedFinite');
        end

        function defaultSettingsAndShortfall(tc)
            settings = rap.sampling();
            tc.verifyEqual(sort(fieldnames(settings)),sort({'destination';'boxCountRange';'groupSizes';'shuffleSeed'}));
            tc.verifyEqual(settings.destination,"euro-pallet");
            tc.verifyEqual(settings.boxCountRange,[10 90]);
            tc.verifyEqual(settings.groupSizes,[50 200 500]);
            tc.verifyEqual(settings.shuffleSeed,20261230);
            data = splitInput(tc);
            tc.verifyError(@() rap.splitOrders(data),'rap:TooFewOrders');
            message = diagnostic(@() rap.splitOrders(data));
            tc.verifyTrue(contains(message,"750"));
            tc.verifyTrue(contains(message,string(tc.Expected.split.counts.unique)));
        end

        function survivorsMatchReference(tc)
            result = rap.splitOrders(splitInput(tc),smallGroups(tc));
            tc.verifyEqual(result.counts,tc.Expected.split.counts);
            tc.verifyEqual(result.uniqueIds,string(tc.Expected.split.uniqueIds(:)));
        end

        function groupsMatchReference(tc)
            result = rap.splitOrders(splitInput(tc),smallGroups(tc));
            ref = tc.Expected.split;
            tc.verifyEqual(result.tuning.orderId,string(ref.tuning.orderId(:)));
            tc.verifyEqual(result.gate1.orderId,string(ref.gate1.orderId(:)));
            tc.verifyEqual(result.final.orderId,string(ref.final.orderId(:)));
            tc.verifyEqual(result.tuning.shuffledIndex,ref.tuning.shuffledIndex(:));
            tc.verifyEqual(result.gate1.shuffledIndex,ref.gate1.shuffledIndex(:));
            tc.verifyEqual(result.final.shuffledIndex,ref.final.shuffledIndex(:));
        end

        function groupsDisjointRanksConsecutive(tc)
            settings = smallGroups(tc);
            r = rap.splitOrders(splitInput(tc),settings);
            ids = [r.tuning.orderId; r.gate1.orderId; r.final.orderId];
            ranks = [r.tuning.shuffledIndex; r.gate1.shuffledIndex; r.final.shuffledIndex];
            tc.verifyEqual(numel(unique(ids)),sum(settings.groupSizes));
            tc.verifyEqual(ranks,(1:sum(settings.groupSizes)).');
            tc.verifyTrue(all(ismember(ids,r.uniqueIds)));
        end

        function deterministicGroups(tc)
            data = splitInput(tc);
            settings = smallGroups(tc);
            a = rap.splitOrders(data,settings);
            b = rap.splitOrders(data,settings);
            settings.shuffleSeed = 1;
            c = rap.splitOrders(data,settings);
            tc.verifyEqual(a,b);
            tc.verifyEqual(a.uniqueIds,c.uniqueIds);
            tc.verifyNotEqual(a.tuning.orderId,c.tuning.orderId);
        end

        function noBoxPayload(tc)
            r = rap.splitOrders(splitInput(tc),smallGroups(tc));
            fields = {'orderId';'shuffledIndex'};
            tc.verifyEqual(sort(fieldnames(r)),sort({'counts';'uniqueIds';'tuning';'gate1';'final'}));
            tc.verifyEqual(sort(fieldnames(r.counts)),sort({'destination';'eligible';'unique'}));
            tc.verifyEqual(sort(fieldnames(r.tuning)),fields);
            tc.verifyEqual(sort(fieldnames(r.gate1)),fields);
            tc.verifyEqual(sort(fieldnames(r.final)),fields);
        end

        function duplicateOrderId(tc)
            text = oneOrder();
            duplicate = [text(1:end-1) ',' text(2:end)];
            file = writeInput(tc,duplicate);
            tc.verifyError(@() rap.loadBedBpp(file),'rap:DataFormat');
        end

        function truncatedJson(tc)
            text = oneOrder();
            file = writeInput(tc,text(1:end-1));
            tc.verifyError(@() rap.loadBedBpp(file),'rap:DataFormat');
        end

        function emptyOrder(tc)
            file = writeInput(tc,'{"90000007":{"properties":{"target":"euro-pallet"},"item_sequence":{}}}');
            tc.verifyError(@() rap.loadBedBpp(file),'rap:DataFormat');
        end

        function recallReferenceVectors(tc)
            [errors,matched] = compareRecall(tc.Expected.recall);
            tc.verifySize(errors,[48 1]);
            tc.verifyTrue(all(errors <= 1e-15));
            tc.verifyTrue(all(matched));
        end

        function recallKnownSelections(tc)
            [a,ha] = rap.assignRecall(1,0.03,100001);
            [b,hb] = rap.assignRecall(10,0.03,100001);
            [c,hc] = rap.assignRecall(30,0.03,100001);
            tc.verifyEqual(find(ha),1);
            tc.verifyEqual(a,0.03,'AbsTol',1e-15);
            tc.verifyEqual(find(hb),[6;10]);
            tc.verifyEqual(b(~hb),repmat(0.00625,8,1),'AbsTol',1e-15);
            tc.verifyEqual(b(hb),[0.125;0.125],'AbsTol',1e-15);
            tc.verifyEqual(find(hc),[14;17;22;24;30]);
            tc.verifyEqual(c(~hc),repmat(0.0072,25,1),'AbsTol',1e-15);
            tc.verifyEqual(c(hc),repmat(0.144,5,1),'AbsTol',1e-15);
        end

        function recallSeedDeterminesPositions(tc)
            [a,ha] = rap.assignRecall(30,0.03,100001);
            [b,hb] = rap.assignRecall(30,0.03,100001);
            [c,hc] = rap.assignRecall(30,0.03,100002);
            tc.verifyEqual(a,b);
            tc.verifyEqual(ha,hb);
            tc.verifyNotEqual(a,c);
            tc.verifyNotEqual(ha,hc);
        end

        function recallRejectsBadCountsAndSeeds(tc)
            tc.verifyError(@() rap.assignRecall(0,0.03,1),'MATLAB:notGreaterEqual');
            tc.verifyError(@() rap.assignRecall(1.5,0.03,1),'MATLAB:expectedInteger');
            tc.verifyError(@() rap.assignRecall(1000001,0.03,1),'MATLAB:notLessEqual');
            tc.verifyError(@() rap.assignRecall([1 2],0.03,1),'MATLAB:expectedScalar');
            tc.verifyError(@() rap.assignRecall(1,0.03,0),'MATLAB:notGreaterEqual');
            tc.verifyError(@() rap.assignRecall(1,0.03,4294944443),'MATLAB:notLessEqual');
            tc.verifyError(@() rap.assignRecall(1,0.03,1.5),'MATLAB:expectedInteger');
            tc.verifyError(@() rap.assignRecall(1,0.03,NaN),'MATLAB:expectedFinite');
        end

        function recallRejectsBadMeans(tc)
            tc.verifyError(@() rap.assignRecall(1,0,1),'rap:RecallRate');
            tc.verifyError(@() rap.assignRecall(1,1,1),'rap:RecallRate');
            tc.verifyError(@() rap.assignRecall(1,NaN,1),'rap:RecallRate');
            tc.verifyError(@() rap.assignRecall(1,Inf,1),'rap:RecallRate');
            tc.verifyError(@() rap.assignRecall(1,0.1i,1),'rap:RecallRate');
            tc.verifyError(@() rap.assignRecall(1,single(0.03),1),'rap:RecallRate');
            tc.verifyError(@() rap.assignRecall(1,[0.01 0.03],1),'rap:RecallRate');
            tc.verifyError(@() rap.assignRecall(9,0.2,1),'rap:RecallRate');
        end

        function allSmallOrdersMatchCompactInput(tc)
            data = rap.loadBedBpp(fullfile(tc.Fixtures,'orders_small.json'));
            valid = compareSmallOrders(data);
            tc.verifyEqual(valid,true(numel(data.orderId),1));
        end

        function orderIdentifiersKeepLeadingZeros(tc)
            data = rap.loadBedBpp(fullfile(tc.Fixtures,'orders_small.json'));
            data.orderId(1) = "00100001";
            order = rap.makeOrder(data,"00100001",1,0.03);
            tc.verifyEqual(order.boxes(1).boxId,"00100001-001");
            tc.verifyEqual(order.boxes(3).boxId,"00100001-003");
            tc.verifyEqual(order.boxes(3).orderId,order.orderId);
            tc.verifyEqual(sort(fieldnames(order)),sort({'orderId';'destination';'boxes';'schemaVersion'}));
        end

        function unknownMaterialFieldsStayUnknown(tc)
            data = splitInput(tc);
            order = rap.makeOrder(data,data.orderId(1),1,0.03);
            tc.verifyTrue(all(arrayfun(@unknownsIntact,order.boxes)));
        end

        function shuffledRankSelectsNextSeed(tc)
            data = splitInput(tc);
            a = rap.makeOrder(data,"91000001",1,0.03);
            b = rap.makeOrder(data,"91000001",2,0.03);
            [p,high] = rap.assignRecall(10,0.03,100002);
            tc.verifyEqual(find([a.boxes.isHighRisk]),[6 10]);
            tc.verifyEqual(find([b.boxes.isHighRisk]),[1 6]);
            tc.verifyEqual([b.boxes.isHighRisk],high.');
            tc.verifyEqual([b.boxes.recallProbability],p.');
            tc.verifyTrue(isequaln(a,rap.makeOrder(data,"91000001",1,0.03)));
        end

        function orderRequiresUniqueMatch(tc)
            data = splitInput(tc);
            tc.verifyError(@() rap.makeOrder(data,"99999999",1,0.03),'rap:UnknownOrder');
            data.orderId(2) = data.orderId(1);
            tc.verifyError(@() rap.makeOrder(data,data.orderId(1),1,0.03),'rap:UnknownOrder');
        end
    end
end

function text = oneOrder()
text = ['{"90000007":{"properties":{"target":"euro-pallet"},"item_sequence":' ...
    '{"1":{"article":"sample-one","length/mm":220,"width/mm":470,' ...
    '"height/mm":300,"weight/kg":7.5,"sequence":1}}}}'];
end

function file = writeInput(tc, text, name)
if nargin < 3
    name = 'input';
end
file = fullfile(tc.Folder,[name '.json']);
writelines(string(text),file,Encoding="UTF-8");
end

function message = diagnostic(call)
message = "";
try
    call();
catch ex
    message = string(ex.message);
end
message = char(message);
end

function data = splitInput(tc)
data = rap.loadBedBpp(fullfile(tc.Fixtures,'split_cases.json'));
end

function settings = smallGroups(tc)
settings = rap.sampling();
settings.groupSizes = reshape(tc.Expected.groupSizes,1,[]);
end

function [errors,matched] = compareRecall(cases)
errors = zeros(numel(cases),1);
matched = false(numel(cases),1);
for i = 1:numel(cases)
    item = cases(i);
    [p,h] = rap.assignRecall(item.n,item.meanRate,item.seed);
    errors(i) = max(abs(p-item.probability(:)));
    matched(i) = isa(p,'double') && islogical(h) && isequal(size(p),[item.n 1]) && ...
        isequal(h,item.isHighRisk(:)) && all(p > 0 & p < 1) && ...
        abs(mean(p)-item.meanRate) <= 1e-12;
end
end

function valid = compareSmallOrders(data)
valid = false(size(data.orderId));
for i = 1:numel(data.orderId)
    order = rap.makeOrder(data,data.orderId(i),i,0.10);
    valid(i) = isempty(rap.validateOrder(order)) && order.orderId == data.orderId(i) && ...
        order.destination == data.destination(i) && isequal(size(order.boxes),[1 data.boxCount(i)]) && ...
        abs(mean([order.boxes.recallProbability])-0.10) <= 1e-12;
    for j = 1:data.boxCount(i)
        b = order.boxes(j);
        row = data.firstBox(i)+j-1;
        valid(i) = valid(i) && b.boxId == string(sprintf('%s-%03d',order.orderId,j)) && ...
            b.orderId == order.orderId && b.productId == data.articles(data.articleIndex(row)) && ...
            b.destination == order.destination && isequal([b.lengthMm b.widthMm b.heightMm],data.dimensionsMm(row,:)) && ...
            b.weightKg == data.weightKg(row) && isequal(b.allowedRotationsDeg,[0 90]) && ...
            b.isSyntheticRecall && unknownsIntact(b);
    end
end
end

function ok = unknownsIntact(b)
ok = b.state == "Received" && b.recallState == "None" && isequaln(b.positionMm,NaN(1,3)) && ...
    isnan(b.deadlineS) && isnan(b.maxLoadKg);
for field = ["sellerId" "lotId" "storageConditions" "robotId" "palletId"]
    ok = ok && isstring(b.(field)) && isscalar(b.(field)) && ismissing(b.(field));
end
for field = ["fragile" "uprightOnly" "valuable"]
    ok = ok && islogical(b.(field)) && isequal(size(b.(field)),[0 0]) && ...
        isequal(b.(field+"Unknown"),true);
end
end
