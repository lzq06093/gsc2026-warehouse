function folder = compare_flow(file,indices)
%COMPARE_FLOW Replay an independent, synthetic five-order corpus, one case per line.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if isfolder(file)
    folder = syntheticBatch(file);
    return
end
lines = readlines(file,Encoding="UTF-8",EmptyLineRule="skip");
if nargin<2
    indices = 1:numel(lines);
end
assert(~isempty(indices) && isrow(indices) && all(diff(indices)>0));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"flow-small-"+string(stamp)+"-JST");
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
    s = 3+mod(n-1,7);
    ranks = 1+mod(3*(s-1)+(0:4),60);
    for j = 1:numel(ranks)
        if iscell(raw.boxes)
            b = reshape(raw.boxes{j},[],4);
        else
            b = reshape(raw.boxes(j,:,:),[],4);
        end
        k = size(b,1);
        x = struct('orderId',"sample",'destination',"Test",'boxCount',k,'firstBox',1,'articles',"Test", ...
            'articleIndex',ones(k,1),'dimensionsMm',b(:,1:3),'weightKg',b(:,4));
        order = rap.makeOrder(x,"sample",50+ranks(j),0.03);
        if j==1
            source = repmat(order,1,60);
        end
        source(ranks(j)) = order;
    end
    [d,W] = rap.flowCase(source,s,"gate");
    [same,key] = rap.flowCrosscheck(d,raw.reference);
    d.conditions = rap.flowCondition(d,same);
    fprintf(fid,'%s\n',jsonencode(struct('index',n,'data',d)));
    assert(same && all(d.conditions),'test:Flow','Case %d differs at %s (%s).',n,key,mat2str(d.conditions));
    counts = counts+[1 numel(W.log) numel(W.jobs) numel(d.calls)];
    if mod(counts(1),50)==0 || n==indices(end)
        fprintf('FLOW cases=%d events=%d trips=%d calls=%d seconds=%.3f\n',counts,toc(timer));
    end
end
end

function folder = syntheticBatch(folder)
%SYNTHETICBATCH Exercise a full set of checkpoints with generated orders.
assert(isfile(fullfile(folder,'synthetic.txt')) && ~isfolder(fullfile(folder,'out','S9')));
x = struct('orderId',"example",'destination',"Test",'boxCount',4,'firstBox',1,'articles',"Test", ...
    'articleIndex',ones(4,1),'dimensionsMm',repmat([300 200 150],4,1),'weightKg',3*ones(4,1));
for k = 1:60
    source(k) = rap.makeOrder(x,"example",50+k,0.03);
end
c = rap.stageRegistry();
stage = c.stages([c.stages.name]=="S9");
synthetic = @(name,where) rap.probeS9(name,where,@() source);
[summary,~] = rap.runStage(folder,synthetic,stage,"explicit",false);
assert(summary.status=="COMPLETE" && summary.probes{end}.details.qualified);
record = fullfile(folder,'out','S9',stage.computeVersion,'f18.mat');
film_gate3(record,fullfile(folder,'synthetic-stills'),true);
end
