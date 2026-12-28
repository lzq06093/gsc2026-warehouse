function run = weakRun(s,i,reference)
%WEAKRUN The controller sees only the exogenous warehouse and script.
work = tic;
problem = "";
trace = "";
d = struct();
try
    [in,opts,plan,choices,items] = rap.weakInput(s,i,reference);
    [d,W] = rap.flowRun(in,opts,plan,choices);
    d = rmfield(d,'seconds');
    d.progress = rap.progressReport(W);
    d.proof = rap.progressChecks(W);
    d.inputSha = rap.gate4Input(in,opts,plan,plan.ranks,strings(1,0));
    if ~isempty(items)
        wide = rap.oversizeCollect(W,in,items);
        d.side = struct('log',wide.log,'items',wide.summary,'legs',wide.legs,'endS',wide.endS,'busyS',wide.busyS);
    end
    q = rap.weakMetrics(d,problem);
catch ex
    problem = string(ex.identifier);
    if problem==""
        problem = "unlabelled";
    end
    if ~isempty(ex.stack)
        trace = string(ex.stack(1).name)+"@"+string(ex.stack(1).line);
    end
    fprintf('E6 observation %s %s\n',problem,trace);
    q = rap.weakMetrics(d,problem);
end
if isinf(q.atS)
    model = rap.warehouseMap("islands");
    q.atS = model.time.limitS;
end
run = struct('problem',problem,'trace',trace,'metrics',q,'data',d,'seconds',toc(work));
end
