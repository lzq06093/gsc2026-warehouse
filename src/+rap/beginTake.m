function W = beginTake(W,p,ids,early,station)
%BEGINTAKE Book the reply once. Only physical return events include exchanges.
pid = W.pallets(p).palletId;
wanted = [W.requests(ids).boxId];
[~,idx] = ismember(W.pallets(p).boxIds,W.ids);
big = isfield(W,'big');
moves = [];
if big && station==W.map.bigLane
    [reply,moves] = rap.topDownArm(W.boxes(idx),wanted,W.map);
else
    if big && any(W.big(idx))
        error('rap:HeavyInput','UR20 cannot fetch a loaded heavy pallet.');
    end
    reply = W.arm(W.boxes(idx),wanted);
end
call = struct('timeS',W.timeS,'palletId',pid,'wanted',wanted,'reply',reply);
dual = isfield(W,'twoArms');
if dual
    call.arm = station;
end
if big
    call.moves = moves;
end
W.armCalls(end+1) = call;
rows = cell(size(reply.decks));
for k = 1:numel(rows)
    deck = reply.decks{k};
    rows{k} = zeros(numel(deck),5);
    for j = 1:numel(deck)
        i = find(W.ids==deck(j).boxId,1);
        rows{k}(j,:) = [i deck(j).xyzMm deck(j).rotationDeg];
    end
end
rest = zeros(0,5);
if early
    ok = reply.ok && numel(rows)==1;
    if ok
        original = rap.flowDeck(W,p);
        [rest,ok] = rap.refitPallet(W.boxes,rows{1},original(numel(idx)+1:end,:));
        if ok && ~isempty(rest)
            lane = find(W.lanes==p,1);
            spaces = W.feed(W.map.feeds(lane,:));
            ok = any(spaces==0 | spaces==rest(1,1));
        end
    end
    if ~ok
        for k = ids
            W.requests(k).deferred = true;
        end
        return
    end
    W.metrics.earlyRuns = W.metrics.earlyRuns+1;
else
    W.metrics.finalRuns = W.metrics.finalRuns+1;
end
for k = ids
    W = rap.flowState(W,find(W.request==k,1),"InProgress");
end
W.take = struct('p',p,'early',early,'reply',reply,'rows',{rows},'rest',rest);
W.metrics.armS = W.metrics.armS+reply.takesS;
if dual
    delay = 0;
    W.take.arm = station;
    for item = reply.back
        i = find(W.ids==item.boxId,1);
        why = "recall";
        if isfield(W,'edit') && W.edit.removed(i)
            why = "dropped";
        end
        [W,swap] = rap.reserveProblem(W,station,i,why);
        delay = delay+swap;
        W = rap.warehouseEvent(W,W.timeS+item.afterS+delay,"Return",item.boxId,pid,"A"+string(station));
    end
    W = rap.bookArm(W,station,"Recall",reply.takesS+delay,p,0);
    return
end
W.armBusy = true;
for item = reply.back
    W = rap.warehouseEvent(W,W.timeS+item.afterS,"Return",item.boxId,pid);
end
W = rap.warehouseEvent(W,W.timeS+reply.takesS,"Recall","",pid);
end
