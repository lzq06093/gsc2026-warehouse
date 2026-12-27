function [ok,key] = gate4Match(d,r)
%GATE4MATCH Reference may only be examined after the warehouse has finished.
[ok,key] = rap.flowCrosscheck(d,r);
if ~ok
    return
end
ok = false;
for name = ["inputSha" "method" "script" "bargains" "report" "side"]
    key = name;
    if isfield(d,name)~=isfield(r,name)
        return
    end
    if isfield(d,name)
        left = jsondecode(jsonencode(d.(name)));
        if ~rap.gate4Equal(left,r.(name))
            return
        end
    end
end
key = "fair";
if isfield(d,'fair')~=isfield(r,'fair')
    return
end
if isfield(d,'fair')
    if d.fair.pallets~=r.fair.pallets || abs(d.fair.erc-r.fair.erc)>1e-10 || ...
            ~isequal(sort(d.fair.poses(:)),sort(string(r.fair.poses(:))))
        return
    end
end
key = "calls";
if numel(d.calls)~=numel(r.calls)
    return
end
for j = 1:numel(d.calls)
    actual = d.calls{j};
    if iscell(r.calls)
        expected = r.calls{j};
    else
        expected = r.calls(j);
    end
    for field = ["timeS" "station" "palletId" "wanted" "members" "takesS" "steps" "finalDeg"]
        key = "calls."+string(j)+"."+field;
        if ~isfield(expected,field) || ~rap.gate4Equal(jsondecode(jsonencode(actual.(field))),expected.(field),field)
            return
        end
    end
end
key = "";
ok = true;
end
