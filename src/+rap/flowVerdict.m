function gate = flowVerdict(rows)
%FLOWVERDICT Only use compatible checkpoint evidence. A negative result is final.
if numel(rows)~=20 || ~isequal([rows.index],1:20) || numel(unique([rows.series]))~=1
    error('rap:FlowGateInput','Expected twenty ordered scenarios of the same series.');
end
pass = false(20,6);
for s = 1:numel(rows)
    row = rows(s);
    if ~row.stalled
        d = row.data;
        if d.plan.index~=s || d.plan.series~=row.series
            error('rap:FlowGateInput','Inconsistent scenario identity.');
        end
        pass(s,:) = rap.flowCondition(d,row.matched);
        if ~isequal(pass(s,:),d.conditions)
            error('rap:FlowGateInput','Inconsistent condition evidence.');
        end
    end
end
gate = struct('series',rows(1).series,'checks',pass,'conditions',all(pass,1), ...
    'qualified',all(pass,'all'),'failed',find(~all(pass,2)).');
end
