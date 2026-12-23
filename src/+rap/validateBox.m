function issues = validateBox(box)
%VALIDATEBOX Return all field errors for one v1 record, without coercion.
issues = strings(0, 1);
if ~isstruct(box) || ~isscalar(box)
    issues = "box: expected one scalar struct";
    return
end
c = rap.config();
for key = ["boxId" "orderId" "sellerId" "productId" "lotId" ...
           "destination" "storageConditions" "robotId" "palletId"]
    check(key, @textOrMissing, "expected nonblank string or string(missing)");
end
for key = ["lengthMm" "widthMm" "heightMm" "weightKg"]
    check(key, @(x) finiteScalar(x) && x > 0, "expected positive finite double");
end
check("allowedRotationsDeg", @(x) validRotations(x, c.horizontalRotationsDeg), ...
    "expected a nonempty unique row subset of [0 90]");
check("deadlineS", @nonnegativeOrUnknown, "expected nonnegative seconds or NaN");
check("maxLoadKg", @nonnegativeOrUnknown, "expected nonnegative kg or NaN");
check("recallProbability", @(x) finiteScalar(x) && x >= 0 && x < 1, ...
    "expected finite double in [0,1)");
check("isSyntheticRecall", @(x) islogical(x) && isscalar(x) && x, ...
    "P1 requires the logical value true");
check("isHighRisk", @(x) islogical(x) && isscalar(x), "expected scalar logical");
check("state", @(x) memberOf(x, c.boxStates), "unknown box state");
check("recallState", @(x) memberOf(x, c.recallStates), "unknown recall state");
check("positionMm", @validPosition, "expected a finite 1-by-3 row or NaN(1,3)");
for key = ["fragile" "uprightOnly" "valuable"]
    flag = key + "Unknown";
    check(flag, @(x) islogical(x) && isscalar(x), "expected scalar logical");
    if isfield(box, flag) && islogical(box.(flag)) && isscalar(box.(flag)) && box.(flag)
        check(key, @(x) islogical(x) && isequal(size(x), [0 0]), ...
            "unknown values require a 0-by-0 logical, not false");
    else
        check(key, @(x) islogical(x) && isscalar(x), "expected scalar logical");
    end
end

    function check(name, predicate, reason)
        if ~isfield(box, name)
            issues(end+1, 1) = name + ": missing field";
        elseif ~predicate(box.(name))
            issues(end+1, 1) = name + ": " + reason;
        end
    end
end

function ok = textOrMissing(x)
ok = isstring(x) && isscalar(x) && (ismissing(x) || strlength(strip(x)) > 0);
end

function ok = finiteScalar(x)
ok = isa(x, 'double') && isreal(x) && isscalar(x) && isfinite(x);
end

function ok = nonnegativeOrUnknown(x)
ok = isa(x, 'double') && isreal(x) && isscalar(x) && ...
    (isnan(x) || (isfinite(x) && x >= 0));
end

function ok = memberOf(x, choices)
ok = isstring(x) && isscalar(x) && ~ismissing(x) && ismember(x, choices);
end

function ok = validPosition(x)
ok = isa(x, 'double') && isreal(x) && isequal(size(x), [1 3]) && ...
    (all(isnan(x)) || all(isfinite(x)));
end

function ok = validRotations(x, rotations)
ok = isa(x, 'double') && isreal(x) && isrow(x) && ~isempty(x) && ...
    all(ismember(x, rotations)) && numel(unique(x)) == numel(x);
end
