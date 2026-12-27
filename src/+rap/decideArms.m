function [W,repeat] = decideArms(W)
%DECIDEARMS One ordered pass. Refill vacant lanes before another pass.
repeat = false;
for j = 1:W.map.armCount
    if isfield(W,'fault') && rap.offline(W,"A"+string(j))
        continue
    end
    arm = W.arms(j);
    if arm.mode=="Stand"
        W.stand = 0;
        W = rap.beginTake(W,arm.p,rap.flowPending(W,arm.p),false,j);
        continue
    elseif arm.mode~="Idle"
        continue
    end
    p = W.lanes(j);
    n = 0;
    if p
        n = numel(W.pallets(p).boxIds);
        if n==numel(W.sequence{p})
            [W,outcome] = rap.flowSeal(W,p,j);
            if outcome=="closed"
                W = rap.flowRecord(W,p,"closed",rap.flowDeck(W,p),n);
            end
            repeat = true;
            continue
        end
    end
    % A feed reservation can precede the pickup on a different lane.
    names = W.map.feedNames(j,:);
    for pos = W.map.feeds(j,:)
        i = W.feed(pos);
        if i && W.returning(i) && ~W.assigned(i) && W.map.feedNames(W.map.feeds==pos)==W.boxes(i).place
            W = rap.bookArm(W,j,"Scan",W.map.time.scanS,0,i);
            break
        end
    end
    if W.arms(j).mode~="Idle"
        continue
    end
    if ~n && ~any(ismember([W.arms.mode],["Stand" "Fetch" "Recall"]))
        for k = find(isnan([W.requests.endedS]))
            i = find(W.request==k,1);
            if W.boxes(i).state~="OnPallet"
                continue
            end
            u = find([W.pallets.palletId]==W.boxes(i).palletId,1);
            if isfield(W,'big') && j~=W.map.bigLane && any(ismember(W.pallets(u).boxIds,W.ids(W.big)))
                continue
            end
            if W.outbound(u) && ~W.loading(u)
                W.outbound(u) = false;
                W.reworked(u) = true;
                W = rap.bookArm(W,j,"Fetch",W.map.time.conveyS,u,0);
                break
            end
        end
    end
    if p && W.arms(j).mode=="Idle"
        i = W.sequence{p}(n+1);
        if ~W.assigned(i) && any(names==W.boxes(i).place)
            W = rap.bookArm(W,j,"Scan",W.map.time.scanS,p,i);
        end
    end
end
end
