function folder = compare_battery(file,indices)
%COMPARE_BATTERY Run a disjoint range of the external seeded controls.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
lines = readlines(file,Encoding="UTF-8",EmptyLineRule="skip");
if nargin<2
    indices = 1:numel(lines);
end
assert(~isempty(indices) && isrow(indices) && all(diff(indices)>0));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"battery-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
timer = tic;
fid = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(fid>=0);
closeFile = onCleanup(@() fclose(fid));
counts = zeros(1,4);
for n = indices
    raw = jsondecode(lines(n));
    assert(raw.index==n);
    d = rap.changeSynthetic(raw);
    fprintf(fid,'%s\n',jsonencode(struct('index',n,'data',d)));
    if ~all(d.faultChecks)
        disp(d.checks);
        error('test:Battery','Failed at case %d.',n);
    end
    counts = counts+[1 numel(d.events) numel(d.jobs) numel(d.calls)];
    if mod(counts(1),25)==0 || n==indices(end)
        fprintf('BATTERY cases=%d events=%d jobs=%d calls=%d seconds=%.3f\n',counts,toc(timer));
    end
end
end
