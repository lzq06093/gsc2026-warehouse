function folder = check_cart(reference,indices)
%CHECK_CART Pair three schedules on the same five tuning orders per group.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if nargin<2
    indices = 1:10;
end
assert(isrow(indices) && ~isempty(indices) && all(ismember(indices,1:10)) && all(diff(indices)>0));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"cart-pilot-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
timer = tic;
source = rap.tuningOrders(50);
m = rap.warehouseMap("islands");
kinds = ["normal" "normal" "urgent" "timed" "official"];
tags = ["base" "priority" "cart"];
for g = indices
    ranks = 5*(g-1)+(1:5);
    sample = source;
    sample(6:10) = source(ranks);
    [in,opts,plan] = rap.flowScenario(sample,2,"rehearsal");
    assert(numel(in)==5 && ~plan.stock && isempty(plan.desired));
    plan.ranks = ranks;
    plan.seed = 20270800+10*g;
    opts.heavyZone = true;
    rush = find(kinds=="urgent");
    ahead = find(kinds~="urgent");
    first = 900;
    count = sum(arrayfun(@(o) numel(o.order.boxes),in(ahead)));
    gap = min(m.time.arrivalGapS,floor((first-1)/count));
    assert(gap>=1);
    last = 0;
    for j = [ahead rush]
        in(j).class = kinds(j);
        n = numel(in(j).order.boxes);
        at = rap.seededOrder(n,plan.seed+j);
        if j==rush
            in(j).arrivalS(at) = first+(0:n-1)*m.time.arrivalGapS;
        else
            in(j).arrivalS(at) = last+(1:n)*gap;
            last = last+n*gap;
        end
    end
    for variant = 1:numel(tags)
        opts.priority = variant>=2;
        opts.expressCart = variant==3;
        stem = compose("g%02d-",g)+tags(variant)+".json";
        [d,W] = rap.flowRun(in,opts,plan,zeros(0,8));
        expected = jsondecode(fileread(fullfile(reference,stem),Encoding="UTF-8"));
        [match,key] = rap.flowCrosscheck(d,expected);
        d.conditions = rap.flowCondition(d,match);
        pathName = fullfile(folder,stem);
        assert(~isfile(pathName));
        fid = fopen(pathName,'wt','n','UTF-8');
        assert(fid>=0);
        closer = onCleanup(@() fclose(fid));
        fprintf(fid,'%s\n',jsonencode(d));
        clear closer
        fprintf('%s checks=%s events=%d jobs=%d seconds=%.3f total=%.3f\n',stem,mat2str(double(d.conditions)), ...
            numel(W.log),numel(W.jobs),d.seconds,toc(timer));
        if ~all(d.conditions)
            disp(d.checks);
            fprintf('First independent difference: %s\n',key);
        end
    end
end
end
