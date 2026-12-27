function folder = compare_supply(pathName,indices)
%COMPARE_SUPPLY Three methods, identical input, including the disabled control.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
lines = readlines(pathName,Encoding="UTF-8",EmptyLineRule="skip");
if nargin<2
    indices = 1:numel(lines);
end
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"supply-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(fid>=0);
closeFile = onCleanup(@() fclose(fid));
modes = ["fixed" "oneway" "twoway"];
total = zeros(1,4);
timer = tic;
for i = indices
    row = jsondecode(lines(i));
    assert(row.index==i && numel(row.runs)==3);
    data = cell(1,3);
    for j = 1:numel(modes)
        assert(string(row.runs(j).supply)==modes(j));
        [d,w] = rap.changeSynthetic(row.runs(j));
        if ~all(d.faultChecks)
            disp(d.checks);
            error('test:Supply','Failure at %d method %s.',i,modes(j));
        end
        if isempty(d.requests)
            d.fair = rap.supplyFair(w);
            if j>1
                assert(isequal(data{1}.fair,d.fair),'test:Supply','Packing or ERC changed at %d.',i);
            end
        end
        data{j} = d;
        total = total+[1 numel(w.log) numel(w.jobs) nnz([w.deckLog.why]=="supply")];
    end
    fprintf(fid,'%s\n',jsonencode(struct('index',i,'data',{data})));
    if mod(i,20)==0 || i==indices(end)
        fprintf('SUPPLY runs=%d events=%d jobs=%d changes=%d seconds=%.3f\n',total,toc(timer));
    end
end
end
