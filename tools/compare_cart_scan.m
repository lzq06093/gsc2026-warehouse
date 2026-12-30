function folder = compare_cart_scan(file,indices)
%COMPARE_CART_SCAN Replay the selected intake inputs with no external data.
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
folder = fullfile(root,'out',"cart-scan-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(fid>=0);
cleanup = onCleanup(@() fclose(fid));
total = zeros(1,4);
start = tic;
for k = indices
    row = jsondecode(lines(k));
    assert(row.index==k && row.vehicle);
    [d,w,in,o] = rap.changeSynthetic(row);
    proof = rap.auditCart(w.map,in,w.log,w.deckLog,w.cartTrace,o.labels,w.problems,w.requests);
    fprintf(fid,'%s\n',jsonencode(struct('index',k,'data',d)));
    if ~all(d.conditions) || ~all(d.faultChecks)
        disp(d.checks);
        error('test:CartScan','Failed at case %d.',k);
    end
    total = total+[1 numel(d.events) numel(d.jobs) nnz(proof.scrap)];
    if mod(total(1),25)==0 || k==indices(end)
        fprintf('INTAKE cases=%d events=%d jobs=%d diverted=%d seconds=%.3f\n',total,toc(start));
    end
end
end
