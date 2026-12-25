function decision = safetyGate(ledger,task)
%SAFETYGATE Check deck geometry on a private copy, independently of dispatch.
validateTask(task);
pid = task.palletId;
p = find([ledger.pallets.palletId] == pid,1);
if isempty(p)
    error('rap:UnknownPallet','Pallet not found.');
end
deck = ledger.pallets(p);
ids = [ledger.boxes.boxId];
kind = task.kind;
bid = task.boxId;
onDeck = false;
if kind == "Load"
    legal = deck.state == "Closed" && ~isempty(deck.boxIds);
else
    j = find(ids == bid,1);
    if isempty(j)
        error('rap:UnknownBox','Box not found.');
    end
    box = ledger.boxes(j);
    onDeck = box.palletId == pid && box.state == "OnPallet" && any(deck.boxIds == bid);
    buffered = box.palletId == pid && box.state == "Buffered" && any(ledger.bufferIds == bid);
    legal = (onDeck && kind ~= "PlaceBack") || (buffered && (kind == "Extract" || kind == "PlaceBack"));
end
if ~legal
    error('rap:IllegalTask','The current pallet or box state precludes this operation.');
end
decision = verdict("before",rap.palletIssues(ledger,pid));
if ~decision.accepted || kind == "Load"
    return
end
if onDeck
    [~,rows] = ismember(deck.boxIds,ids);
    boxes = ledger.boxes(rows);
    sides = [[boxes.lengthMm].' [boxes.widthMm].'];
    turn = [boxes.rotationDeg] == 90;
    sides(turn,:) = sides(turn,[2 1]);
    above = rap.blockers([vertcat(boxes.positionMm) sides [boxes.heightMm].']);
    target = deck.boxIds == bid;
    covers = deck.boxIds(above(target,:));
    if ~isempty(covers)
        decision = verdict("lift","lift: "+covers(:)+" rests above "+bid);
        return
    end
    deck.boxIds(target) = [];
elseif kind == "PlaceBack"
    ledger.boxes(j).positionMm = task.xyzMm;
    ledger.boxes(j).rotationDeg = task.rotationDeg;
    ledger.boxes(j).positionFrame = "Pallet";
    ledger.boxes(j).state = "OnPallet";
    deck.boxIds(end+1) = bid;
end
% Also audit removals and buffered extractions as an invariant check.
[~,rows] = ismember(deck.boxIds,ids);
remaining = ledger.boxes(rows);
deck.totalWeightKg = sum([remaining.weightKg]);
deck.topMm = 0;
if ~isempty(remaining)
    xyz = vertcat(remaining.positionMm);
    deck.topMm = max(xyz(:,3)+[remaining.heightMm].');
end
ledger.pallets(p) = deck;
decision = verdict("after",rap.palletIssues(ledger,pid));
end

function d = verdict(phase,issues)
d = struct('accepted',isempty(issues),'phase',"",'issues',issues(:),'reason',"");
if ~d.accepted
    d.phase = phase;
    d.reason = phase+": "+strjoin(d.issues,"; ");
end
end

function validateTask(t)
fields = {'kind','actor','palletId','boxId','xyzMm','rotationDeg'};
if ~isstruct(t) || ~isscalar(t) || numel(fieldnames(t)) ~= 6 || ~all(isfield(t,fields)) || ...
        ~label(t.kind) || ~ismember(t.kind,["Buffer" "Extract" "PlaceBack" "Load" "MakeRoom"]) || ...
        ~label(t.actor) || t.actor ~= "system" || ~label(t.palletId) || ...
        ~isstring(t.boxId) || ~isscalar(t.boxId) || ...
        ~isa(t.xyzMm,'double') || ~isreal(t.xyzMm) || ~isequal(size(t.xyzMm),[1 3]) || ...
        ~isa(t.rotationDeg,'double') || ~isreal(t.rotationDeg) || ~isscalar(t.rotationDeg)
    invalid();
end
if (t.kind == "Load" && ~ismissing(t.boxId)) || (t.kind ~= "Load" && ~label(t.boxId))
    invalid();
end
pose = [t.xyzMm t.rotationDeg];
if t.kind == "PlaceBack"
    if ~all(isfinite(pose))
        invalid();
    end
elseif ~all(isnan(pose))
    invalid();
end
end

function ok = label(x)
ok = isstring(x) && isscalar(x) && ~ismissing(x) && strlength(strip(x)) > 0;
end

function invalid()
error('rap:GateInput','Expected a supported automatic gate task with a valid pose or placeholders.');
end
