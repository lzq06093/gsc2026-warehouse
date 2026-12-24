function issues = validateOrder(order)
%VALIDATEORDER Return all errors for one v1 order record, without coercion.
issues = strings(0, 1);
if ~isstruct(order) || ~isscalar(order)
    issues = "order: expected one scalar struct";
    return
end
c = rap.config();
check("orderId", @nonblankText, "expected nonblank string, not string(missing)");
check("destination", @textOrMissing, "expected nonblank string or string(missing)");
check("schemaVersion", @(x) nonblankText(x) && x == c.schemaVersion, ...
    "expected " + c.schemaVersion);
check("boxes", @validBoxes, "expected a nonempty struct row or column");
if ~isfield(order, "boxes") || ~validBoxes(order.boxes)
    return
end
orderIdKnown = isfield(order, "orderId") && nonblankText(order.orderId);
ids = strings(numel(order.boxes), 1);
for k = 1:numel(order.boxes)
    item = order.boxes(k);
    prefix = "boxes(" + k + ").";
    issues = [issues; prefix + rap.validateBox(item)];
    if orderIdKnown && isfield(item, "orderId") && textOrMissing(item.orderId) ...
            && ~isequal(item.orderId, order.orderId)
        issues(end+1, 1) = prefix + "orderId: expected the orderId of the order";
    end
    if ~isfield(item, "boxId") || ~textOrMissing(item.boxId)
        continue
    end
    if ismissing(item.boxId)
        issues(end+1, 1) = prefix + "boxId: missing ID cannot be checked for duplicates";
        continue
    end
    first = find(ids == item.boxId, 1);
    if isempty(first)
        ids(k) = item.boxId;
    else
        issues(end+1, 1) = prefix + "boxId: duplicate of boxes(" + first + ")";
    end
end

    function check(name, predicate, reason)
        if ~isfield(order, name)
            issues(end+1, 1) = name + ": missing field";
        elseif ~predicate(order.(name))
            issues(end+1, 1) = name + ": " + reason;
        end
    end
end

function ok = nonblankText(x)
ok = isstring(x) && isscalar(x) && ~ismissing(x) && strlength(strip(x)) > 0;
end

function ok = textOrMissing(x)
ok = isstring(x) && isscalar(x) && (ismissing(x) || strlength(strip(x)) > 0);
end

function ok = validBoxes(x)
ok = isstruct(x) && ~isempty(x) && isvector(x);
end
