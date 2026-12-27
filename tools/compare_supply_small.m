function folder = compare_supply_small(pathName,indices)
%COMPARE_SUPPLY_SMALL Check each static schedule, not just the best clock.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
inputs = readlines(pathName,EmptyLineRule="skip");
if nargin<2
    indices = 1:numel(inputs);
end
assert(isrow(indices) && all(diff(indices)>0) && ~isempty(indices));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"supply-small-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
file = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(file>=0);
closer = onCleanup(@() fclose(file));
timer = tic;
count = 0;
for k = indices
    row = jsondecode(inputs(k));
    assert(row.index==k);
    got = rap.supplySmall(row);
    fprintf(file,'%s\n',jsonencode(got));
    assert(isequal(got.sequences(:),string(row.sequences(:))) && isequal(got.finish(:),row.finish(:)) && ...
        isequal(got.methods(:),row.methods(:)),'test:Single','Mismatch at case %d.',k);
    count = count+numel(got.finish);
    fprintf('Small %d orders=%d total=%d seconds=%.3f\n',k,numel(got.finish),count,toc(timer));
end
end
