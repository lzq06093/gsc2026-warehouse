function [ok,field] = flowCrosscheck(d,ref)
%FLOWCROSSCHECK Compare the completed run with the independent control.
% No expected events are available to the warehouse scheduler.
ok = false;
field = "plan";
for key = ["series" "index" "knownS" "stock" "seed" "ranks" "removed" "desired"]
    field = "plan."+key;
    if ~isfield(ref,'plan') || ~isfield(ref.plan,key)
        return
    end
    a = d.plan.(key);
    b = ref.plan.(key);
    if isstring(a)
        b = string(b);
    end
    if ~isequal(a(:),b(:))
        return
    end
end
for key = ["ids" "events" "jobs" "decks" "tracks"]
    field = key;
    if ~isfield(ref,key) || ~isequal(d.(key)(:),reshape(string(ref.(key)),[],1))
        return
    end
end
for key = ["choices" "stops" "arrivals"]
    field = key;
    a = d.(key);
    b = ref.(key);
    if ~isequal(a(:),b(:)) || (~isvector(a) && ~isempty(a) && ~isequal(size(a),size(b)))
        return
    end
end
for key = ["labels" "requests"]
    field = key;
    a = d.(key);
    b = ref.(key);
    if numel(a)~=numel(b)
        return
    end
    for i = 1:numel(a)
        if ~isequaln(orderfields(jsondecode(jsonencode(a(i)))),orderfields(b(i)))
            return
        end
    end
end
ok = true;
field = "";
end
