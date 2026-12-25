function [tasks, clearIds, extra] = recallTasks(ledger)
%RECALLTASKS Offer every eligible action in the highest nonempty class.
% The second output exposes the unblocked deck boxes for manual handling.
pid = ledger.activePalletId;
tasks = repmat(struct('kind',"",'palletId',pid,'boxId',string(missing)),1,0);
clearIds = strings(1,0);
extra = tasks;
if ismissing(pid)
    return
end
boxes = ledger.boxes;
ids = [boxes.boxId];
here = [boxes.palletId] == pid;
deck = ledger.pallets([ledger.pallets.palletId] == pid).boxIds;
[~,idx] = ismember(deck,ids);
geometry = zeros(numel(deck),6);
for i = 1:numel(idx)
    b = boxes(idx(i));
    sides = [b.lengthMm b.widthMm];
    if b.rotationDeg == 90
        sides = fliplr(sides);
    end
    geometry(i,:) = [b.positionMm sides b.heightMm];
end
above = rap.blockers(geometry);
clearIds = deck(~any(above,2));
held = ids(here & [boxes.state] == "InTransit");
wanted = ids(here & [boxes.recallState] == "InProgress");
pending = ledger.requestIds(ismember(ledger.requestIds,wanted));
buffer = ledger.bufferIds(ismember(ledger.bufferIds,ids(here)));
inBuffer = pending(ismember(pending,buffer));
clear = pending(ismember(pending,clearIds));
if ~isempty(held)
    tasks = offer("Return",pid,held);
elseif ~isempty(inBuffer)
    tasks = offer("Extract",pid,inBuffer);
elseif ~isempty(clear)
    tasks = offer("Extract",pid,clear);
elseif ~isempty(pending)
    cover = any(above(ismember(deck,pending),:),1);
    eligible = cover & ismember(deck,clearIds) & [boxes(idx).recallState] == "None";
    tasks = offer("Buffer",pid,fliplr(deck(eligible)));
elseif ~isempty(buffer)
    tasks = offer("PlaceBack",pid,fliplr(buffer));
else
    tasks = offer("Close",pid,string(missing));
end
% Optional access moves never displace a normal priority class.
if nargout >= 3 && ~isempty(deck) && isempty(held) && (~isempty(pending) || ~isempty(buffer))
    normal = [tasks([tasks.kind] == "Buffer").boxId];
    eligible = ismember(deck,clearIds) & [boxes(idx).recallState] == "None";
    if ~isempty(normal)
        eligible = eligible & ~ismember(deck,normal);
    end
    extra = offer("MakeRoom",pid,fliplr(deck(eligible)));
end
end

function tasks = offer(kind,pid,ids)
tasks = repmat(struct('kind',kind,'palletId',pid,'boxId',string(missing)),1,numel(ids));
for i = 1:numel(ids)
    tasks(i).boxId = ids(i);
end
end
