function folder = check_battery(reference,groups)
%CHECK_BATTERY Paired v38 schedules with four fixed initial energy profiles.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if nargin<2
    groups = 1:10;
end
assert(isrow(groups) && ...
    ~isempty(groups) && all(ismember(groups,1:10)) && all(diff(groups)>0));
tags = ["full" "half" "thirty" "mixed"];
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"battery-pilot-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
timer = tic;
source = rap.tuningOrders(50);
m = rap.warehouseMap("islands");
kinds = ["normal" "normal" "urgent" "timed" "official"];
types = ["stock" "through"];
for g = groups
    ranks = 5*(g-1)+(1:5);
    mixed = [10 15 20 30 50 80 100];
    mixed = mixed(rap.seededOrder(size(m.robots,1),20284290+g));
    for s = 1:2
        sample = source;
        sample(5*(s-1)+(1:5)) = source(ranks);
        [in,opts,plan] = rap.flowScenario(sample,s,"rehearsal");
        assert(numel(in)==5 && plan.stock==(s==1) && isempty(plan.desired));
        plan.ranks = ranks;
        plan.seed = 20270800+10*g;
        opts.priority = true;
        past = 0;
        for j = 1:numel(in)
            in(j).class = kinds(j);
            n = numel(in(j).order.boxes);
            at = rap.seededOrder(n,plan.seed+j);
            in(j).arrivalS(at) = (past+(1:n))*m.time.arrivalGapS;
            past = past+n;
        end
        settings = [repmat([100;50;30],1,opts.robots);mixed];
        for variant = 1:numel(tags)
            opts.battery = struct('start',settings(variant,:)*(13*3600/100));
            stem = compose("g%02d-",g)+types(s)+"-"+tags(variant)+".json";
            [d,W] = rap.flowRun(in,opts,plan,zeros(0,8));
            d.initial = opts.battery.start;
            expected = jsondecode(fileread(fullfile(reference,stem),Encoding="UTF-8"));
            [match,key] = rap.flowCrosscheck(d,expected);
            d.conditions = rap.flowCondition(d,match);
            file = fullfile(folder,stem);
            assert(~isfile(file));
            fid = fopen(file,'wt','n','UTF-8');
            assert(fid>=0);
            closer = onCleanup(@() fclose(fid));
            fprintf(fid,'%s\n',jsonencode(d));
            clear closer
            fprintf('%s checks=%s events=%d jobs=%d seconds=%.3f total=%.3f\n', ...
                stem,mat2str(double(d.conditions)),numel(W.log),numel(W.jobs),d.seconds,toc(timer));
            if ~all(d.conditions)
                disp(d.checks);
                fprintf('First independent difference: %s\n',key);
            end
        end
    end
end
end
