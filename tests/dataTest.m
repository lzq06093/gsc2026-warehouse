classdef dataTest < matlab.unittest.TestCase
    % Synthetic inputs only. No stage invokes this suite in v08.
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
            tc.verifyNotEmpty(diagnostic(@() rap.seededOrder(0,1)));
            tc.verifyNotEmpty(diagnostic(@() rap.seededOrder(1000001,1)));
            tc.verifyNotEmpty(diagnostic(@() rap.seededOrder(1.5,1)));
            tc.verifyNotEmpty(diagnostic(@() rap.seededOrder(3,0)));
            tc.verifyNotEmpty(diagnostic(@() rap.seededOrder(3,4294944443)));
            tc.verifyNotEmpty(diagnostic(@() rap.seededOrder(3,1.5)));
            tc.verifyNotEmpty(diagnostic(@() rap.seededOrder(3,NaN)));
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
