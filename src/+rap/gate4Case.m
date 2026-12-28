function [row,w] = gate4Case(name,source,series,control)
%GATE4CASE Each A job executes twice from the identical immutable input.
spec = rap.gate4Spec(name,series);
[in,opts,plan,choices,meta] = rap.gate4Scenario(name,source,series);
[d,w] = observe(in,opts,plan,choices,meta,spec);
repeat = strings(1,0);
if spec.a
    before = jsonencode(d);
    other = observe(in,opts,plan,choices,meta,spec);
    after = jsonencode(other);
    repeat = [rap.gate4Hash(before) rap.gate4Hash(after)];
    equal = strcmp(before,after);
else
    equal = true;
end
[matched,field] = rap.gate4Match(d,control);
d.conditions = rap.flowCondition(d,matched);
d.faultChecks = rap.faultCondition(d,matched);
row = struct('name',spec.name,'series',series,'stalled',false,'diagnostic',"", ...
    'matched',matched,'difference',field,'equal',equal,'repeat',repeat,'data',d);
end

function [d,w] = observe(in,opts,plan,choices,meta,spec)
[d,w] = rap.flowRun(in,opts,plan,choices);
d = rmfield(d,'seconds');
if isfield(d,'bargainSeconds')
    d = rmfield(d,'bargainSeconds');
end
d.method = spec.method;
d.script = meta.script;
d.inputSha = meta.inputSha;
d.progress = rap.progressReport(w);
if isfield(w,'bargains')
    d.rounds = [w.bargains.rounds];
else
    d.rounds = zeros(1,0);
end
if spec.a && spec.index<=5
    d.fair = rap.supplyFair(w);
end
divert = ismember(plan.series,["practice" "repeat"]) && any(ismember(d.rejected,["size" "weight" "bigArm"]));
if ~isempty(meta.items) || divert
    w.oversize = rap.oversizeCollect(w,in,reshape(meta.items,1,[]));
    side = w.oversize;
    d.side = struct('log',side.log,'items',side.summary,'legs',side.legs, ...
        'endS',side.endS,'busyS',side.busyS,'sentAsItem',side.sentAsItem);
end
end
