function folder = check_gate3_heavy(reference,enabled,indices)
%CHECK_GATE3_HEAVY Compare fixed schedules outside S9. Index zero adds load pairs.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if nargin<3
    indices = 0:20;
end
assert(islogical(enabled) && isscalar(enabled) && isrow(indices) && ...
    ~isempty(indices) && all(ismember(indices,0:20)) && all(diff(indices)>0));
mode = "off";
if enabled
    mode = "on";
end
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"heavy-"+mode+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
timer = tic;
prior = jsondecode(fileread(fullfile(root,'results','p3_flow.json'),Encoding="UTF-8"));
assert(numel(prior.rows)==20 && prior.gate.qualified);
if any(indices==0)
    orders = rap.tuningOrders(50);
    pairs(orders,"rehearsal");
    orders = rap.gateOrders(120);
    pairs(orders,"gate");
end
orders = rap.gateOrders(60);
for s = indices(indices>0)
    [in,opts,plan] = rap.flowScenario(orders,s,"gate");
    r = prior.rows(s);
    assert(isequal(r.ranks(:),plan.ranks(:)) && r.index==s);
    choices = zeros(numel(r.recalls),8);
    list = ["expected" "inbound" "rack" "robot" "feed" "deck" "sealed"];
    contents = [in.order];
    boxes = [contents.boxes];
    for j = 1:numel(r.recalls)
        a = r.recalls(j);
        choices(j,:) = [find(list==string(a.wanted)) find(list==string(a.actual)) a.box ...
            a.startS a.endS a.timeS a.candidates a.selected];
        opts.recalls(j) = struct('boxId',boxes(a.box).boxId,'timeS',a.timeS);
    end
    verify(compose("f%02d",s),in,opts,plan,choices);
end

    function pairs(source,series)
        m = rap.heavyMap(rap.warehouseMap("islands"));
        special = false(1,numel(source));
        for k = 1:numel(source)
            for b = reshape(source(k).boxes,1,[])
                [~,big] = rap.inspectBox(m,b);
                special(k) = special(k) || big;
            end
        end
        ordinary = find(~special).';
        fprintf('Group %s eligible=%d heavy orders=%d\n',series,numel(source),nnz(special));
        for h = find(special)
            near = sortrows([abs(ordinary-h) ordinary]);
            ranks = sort([h near(1:4,2).']);
            if series=="rehearsal"
                sample = source;
                start = 6;
            else
                sample = source(1:60);
                start = 4;
            end
            sample(start:start+4) = source(ranks);
            [data,settings,info] = rap.flowScenario(sample,2,series);
            assert(numel(data)==5,'test:Heavy','A local five-order group exceeds the input cap.');
            info.ranks = ranks;
            verify(compose("%s-%03d",series,h),data,settings,info,zeros(0,8));
        end
    end

    function verify(tag,data,settings,info,picks)
        settings.heavyZone = enabled;
        [observed,W] = rap.flowRun(data,settings,info,picks);
        stem = tag+"-"+mode+".json";
        expected = jsondecode(fileread(fullfile(reference,stem),Encoding="UTF-8"));
        [match,key] = rap.flowCrosscheck(observed,expected);
        observed.conditions = rap.flowCondition(observed,match);
        name = fullfile(folder,stem);
        assert(~isfile(name));
        fid = fopen(name,'wt','n','UTF-8');
        assert(fid>=0);
        closer = onCleanup(@() fclose(fid));
        fprintf(fid,'%s\n',jsonencode(observed));
        clear closer
        fprintf('%s %s checks=%s events=%d trips=%d rejected=%d seconds=%.3f total=%.3f\n', ...
            tag,mode,mat2str(double(observed.conditions)),numel(W.log),numel(W.jobs), ...
            nnz(observed.rejected~=""),observed.seconds,toc(timer));
        if ~all(observed.conditions)
            disp(observed.checks);
            fprintf('First independent difference: %s\n',key);
        end
    end
end
