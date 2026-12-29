function list = weakChildren(s)
%WEAKCHILDREN Same candidate order as v44 reduce_stall.candidates on explicit rows.
%   Inputs - Explicit scenario.
%   Outputs - Ordered candidates for deletion or simplification.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Local identifiers include rap:WeakReduction.
assert(isfield(s,'fixed'),'rap:WeakReduction','Freeze the input before reducing.');
list = {};
for field = ["recalls" "stops" "closures" "failures" "unreadable" "changes" "oversize"]
    v = s.(field);
    if isstruct(v)
        for k = 1:numel(v)
            d = s;
            d.(field)(k) = [];
            list{end+1} = d;
        end
    else
        for k = 1:size(v,1)
            d = s;
            d.(field)(k,:) = [];
            if field=="oversize"
                d.fixed.side(k) = [];
            end
            list{end+1} = d;
        end
    end
end
for j = 1:numel(s.boxes)
    if numel(s.boxes)>1
        list{end+1} = remove(s,j,0);
    end
    if s.boxes(j)>1
        for k = 1:s.boxes(j)
            list{end+1} = remove(s,j,k);
        end
    end
end
end

function d = remove(d,order,box)
base = sum(d.boxes(1:order-1));
if box==0
    removeIds = base+(1:d.boxes(order));
    d.boxes(order) = [];
    d.fixed.ranks(order) = [];
    d.urgent(d.urgent==order) = [];
    d.urgent(d.urgent>order) = d.urgent(d.urgent>order)-1;
else
    removeIds = base+box;
    d.boxes(order) = d.boxes(order)-1;
end
d.fixed.rows(removeIds,:) = [];
for field = ["recalls" "unreadable" "heavy"]
    v = d.(field);
    if box==0
        v(v(:,1)==order,:) = [];
        v(v(:,1)>order,1) = v(v(:,1)>order,1)-1;
    else
        v(v(:,1)==order & v(:,2)==box,:) = [];
        later = v(:,1)==order & v(:,2)>box;
        v(later,2) = v(later,2)-1;
    end
    d.(field) = v;
end
for k = numel(d.changes):-1:1
    c = d.changes(k);
    if box==0
        if c.order==order
            d.changes(k) = [];
        elseif c.order>order
            d.changes(k).order = c.order-1;
        end
    elseif c.order==order && c.kind=="drop"
        if c.value==box
            d.changes(k) = [];
        elseif c.value>box
            d.changes(k).value = c.value-1;
        end
    end
end
end
