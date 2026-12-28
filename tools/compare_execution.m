function output = compare_execution(indices)
%COMPARE_EXECUTION Independent seeded floor inputs, full MATLAB loop, no Simulink.
if nargin<1
    indices = 1:1000;
end
here = fileparts(fileparts(mfilename('fullpath')));
stamp = char(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
output = fullfile(here,'out',sprintf('timing-%04d-%s-JST',indices(1),stamp));
assert(~isfolder(output));
mkdir(output);
fprintf('Output: %s\n',output);
f = fopen(fullfile(output,'observed.jsonl'),'wb');
assert(f>=0);
cleanup = onCleanup(@()fclose(f));
timer = tic;
m = rap.warehouseMap("islands");
for n = indices
    [in,opts] = context(n,m);
    W = rap.runWarehouse(m,in,opts);
    assert(isempty(rap.validateWarehouse(W)) && isempty(rap.auditTraffic(m,W)));
    G = rap.executionOrder(W);
    z = rap.executionProgram(G,n+100,mod(n,2)==0);
    H = rap.warehouseLoop(z);
    grants = rap.executionGrants(G,H);
    at = find(G.rows(:,1)==1 & G.rows(:,2)==1,1);
    times = unique([0 20 grants(at,3)+[0 5 19 40] grants(at,4)+[-1 0 1] (20:10:90)*z.timing.period]);
    points = rap.executionPoses(H(times+1,:),z.timing);
    summary = struct('index',n,'nodeSha',rap.executionHash(G.rows),'edgeSha',rap.executionHash(G.edges), ...
        'events',numel(W.log),'segments',size(G.rows,1),'links',size(G.edges,1), ...
        'samples',size(H,1),'times',times,'poses',points,'grantSha',rap.executionHash(grants));
    fprintf(f,'%s\n',jsonencode(summary));
    clear H
    if mod(find(n==indices,1),50)==0
        fprintf('Execution comparison %04d elapsed %.3f\n',n,toc(timer));
    end
end
fprintf('Execution done %04d seconds %.3f\n',numel(indices),toc(timer));
end

function [in,opts] = context(n,m)
u = reshape(rap.seededOrder(16,202749000+n),1,[]);
counts = 1+mod(u(1:2),3);
notice = [15 10].*u(3:4);
offset = 4;
for j = 1:numel(counts)
    count = counts(j);
    id = compose("O%02d",j);
    dims = [300+10*u(13) 200+5*u(14) 150+5*u(15)];
    c = struct('orderId',id,'destination',"Test",'boxCount',count,'firstBox',1,'articles',"Test", ...
        'articleIndex',ones(count,1),'dimensionsMm',repmat(dims,count,1),'weightKg',(1+mod(u(16),5))*ones(count,1));
    in(j).order = rap.makeOrder(c,id,j,.03);
    in(j).knownS = notice(j);
    in(j).dueS = m.time.firstDueS+(j-1)*m.time.truckS;
    in(j).arrivalS = 6*u(offset+(1:count));
    offset = offset+count;
end
opts = struct('traffic',true,'twoArms',true,'slotCount',numel(m.slots),'robots',size(m.robots,1));
if mod(n,7)==0 && counts(2)>1
    opts.labels = struct('boxId',"O02-001",'problem',"unreadable");
end
end
