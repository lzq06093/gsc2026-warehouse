function v = gate4Verdict(rows)
%GATE4VERDICT Compare all policies and episodes from immutable finished jobs.
names = rap.gate4Jobs();
if ~isequal([rows.name],names) || numel(unique([rows.series]))~=1
    error('rap:Gate4Input','Expected one complete ordered set of gate-four records.');
end
a = false(30,4);
b = false(20,6);
literal = false(1,20);
for j = 1:numel(names)
    r = rows(j);
    if r.stalled
        continue
    end
    d = r.data;
    s = rap.gate4Spec(r.name,r.series);
    if d.plan.index~=s.index || d.plan.series~=s.series || d.plan.seed~=s.seed || ...
            ~isequal([d.plan.ranks(d.plan.ranks>0) d.plan.removed],s.ranks) || d.method~=s.method
        error('rap:Gate4Input','The trial and its schedule differ.');
    end
    [checks,strict] = rap.gate4Audit(d,r.matched);
    if s.a
        a(j,3) = all(checks(1:5));
        first = rmfield(d,'faultChecks');
        first.conditions = rap.flowCondition(first,false);
        digest = rap.gate4Hash(jsonencode(first));
        rounds = zeros(1,0);
        if isfield(d,'bargains') && ~isempty(d.bargains)
            for line = d.bargains
                parts = split(line,"|");
                rounds(end+1) = str2double(parts(5));
            end
        end
        a(j,4) = r.matched && r.equal && isequal(r.repeat,[digest digest]) && ...
            isequal(rounds,d.rounds) && all(rounds>=0 & rounds<=3);
    else
        b(s.index,:) = checks;
        literal(s.index) = strict;
    end
end
for i = 1:10
    ix = 3*(i-1)+(1:3);
    if any([rows(ix).stalled])
        continue
    end
    x = rows(ix(1)).data;
    y = rows(ix(2)).data;
    z = rows(ix(3)).data;
    a(ix,1) = strlength(x.inputSha)==64 && isequal(x.inputSha,y.inputSha,z.inputSha);
    a(ix,2) = i>5 || isequal(x.fair,y.fair,z.fair);
end
failed = names(~[all(a,2);all(b,2)].');
v = struct('series',rows(1).series,'a',a,'b',b,'passA',all(a,1),'passB',all(b,1), ...
    'editOnly',literal,'qualified',isempty(failed),'failed',failed);
end
