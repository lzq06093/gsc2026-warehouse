function folder = compare_pack_search(input,indices)
%COMPARE_PACK_SEARCH Check archived ID hashes or run a synthetic search bank.
%   Inputs - "hashes" alone, or a synthetic JSONL file and increasing case numbers.
%   Outputs - New local folder of digests or synthetic trajectories.
%   Units - Shuffled ranks, millimetres, seconds, pallet counts and expected moves.
%   Errors - test:SearchArchive, test:SearchInput or test:SearchOutput.
root = fileparts(fileparts(mfilename('fullpath')));
oldPath = path;
restore = onCleanup(@() path(oldPath));
addpath(fullfile(root,'src'));
if nargin==1
    assert(isequal(input,"hashes"),'test:SearchInput','Only digest checks are available.');
    result = reservations(fullfile(root,'dist','T2_v09_S2_local_results.zip'));
    folder = destination(root,"groups");
    [fid,finish] = writer(folder,'hashes.json');
    fprintf(fid,'%s\n',jsonencode(result));
    disp(jsonencode(result));
    return
end
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0) && ...
    all(indices==fix(indices) & indices>=1 & indices<=1000), ...
    'test:SearchInput','Invalid synthetic range.');
lines = readlines(input,Encoding="UTF-8",EmptyLineRule="skip");
assert(numel(lines)==1000,'test:SearchInput','Expected 1000 synthetic orders.');
folder = destination(root,"search-"+indices(1));
[fid,finish] = writer(folder,'observed.jsonl');
timer = tic;
for i = indices
    row = jsondecode(lines(i));
    assert(strcmp(row.label,'synthetic') && row.index==i && row.rank==60000+i, ...
        'test:SearchInput','Synthetic case identity.');
    order = rap.pilotBoxes(row.boxes,row.rank);
    runs = rap.searchExperiment(order,row.rank,20);
    obs = struct('index',i,'rank',row.rank,'label',"synthetic",'runs',runs);
    fprintf(fid,'%s\n',jsonencode(obs));
    if mod(i,25)==0 || i==indices(end)
        fprintf('Synthetic through %d of %d at %.3f s.\n',i,indices(end),toc(timer));
    end
end
end

function result = reservations(file)
% Authenticate the original archive, then decode just the uniqueIds array in memory.
fid = fopen(file,'rb');
assert(fid>0,'test:SearchArchive','Missing S2 archive.');
finish = onCleanup(@() fclose(fid));
bytes = fread(fid,24876,'*uint8');
engine = java.security.MessageDigest.getInstance('SHA-256');
raw = typecast(engine.digest(typecast(bytes,'int8')),'uint8');
digest = string(lower(reshape(dec2hex(raw,2).',1,[])));
assert(numel(bytes)==24875 && digest=="aaa03108df2d06ff406b387a54e579a34d1c62acbbcaa1713d946b1a72832c01", ...
    'test:SearchArchive','S2 archive changed.');
outer = java.util.zip.ZipInputStream(java.io.ByteArrayInputStream(typecast(bytes,'int8')));
closeOuter = onCleanup(@() outer.close());
seek(outer,"results_v09_S2_");
inner = java.util.zip.ZipInputStream(outer);
closeInner = onCleanup(@() inner.close());
seek(inner,"summary.json");
data = java.io.ByteArrayOutputStream();
b = inner.read();
while b>=0
    data.write(b);
    b = inner.read();
end
text = native2unicode(typecast(data.toByteArray(),'uint8').','UTF-8');
tokens = regexp(text,'"uniqueIds"\s*:\s*(\[[^\]]+\])','tokens');
assert(numel(tokens)==1,'test:SearchArchive','Missing or repeated uniqueIds.');
ids = string(jsondecode(tokens{1}{1}));
assert(rap.gate4Hash(join(ids,newline))=="4c8da4547189266fe0af28756c579862f81576c0141efac68a79cdd21feac961", ...
    'test:SearchArchive','Unexpected identifier inventory.');
result = rap.searchGroups(ids);
assert(result.tuning2.orderIdsSha256=="f03f350529f6006540074f137a441c31ea8a1e35e7d075ecd71f7c7271dc2dfa" && ...
    result.check2.orderIdsSha256=="6cd5b17fdb7a66fd4ee99921d05ae4c5ddd7d9b55f5c235de1f0bfbd27098b6a", ...
    'test:SearchArchive','Reservation mismatch.');
end

function seek(stream,prefix)
entry = stream.getNextEntry();
while ~isempty(entry) && ~startsWith(string(entry.getName()),prefix)
    entry = stream.getNextEntry();
end
assert(~isempty(entry),'test:SearchArchive','Required S2 member missing.');
end

function folder = destination(root,tag)
stamp = string(datetime('now',TimeZone="Asia/Tokyo",Format="yyyyMMdd-HHmmss-SSS"));
folder = fullfile(root,'out',tag+"-"+stamp+"-JST");
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
end

function [fid,finish] = writer(folder,name)
fid = fopen(fullfile(folder,name),'wb');
assert(fid>0,'test:SearchOutput','Cannot open observation file.');
finish = onCleanup(@() fclose(fid));
end
