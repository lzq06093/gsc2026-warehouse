function [W,tasks] = islandBatch(W,skip,limit)
%ISLANDBATCH Reserve slots immediately, including earlier jobs in this batch.
map = W.map;
tasks = struct('kind',{},'box',{},'destination',{},'fromCell',{},'toCell',{});
for row = W.transfers.'
    i = row(1);
    if skip(i) || W.assigned(i)
        continue
    end
    from = map.stops(map.names==W.boxes(i).place,:);
    if row(2)<0
        kind = "Return";
        target = "RET";
    elseif row(2)>0
        kind = "Supply";
        target = map.feedList(row(2));
    else
        kind = "Store";
        if isfield(W,'fault') && W.fault.reserve(i)
            slot = find(W.shelf==i,1);
            island = W.slotIsland(slot);
        else
            [island,slot] = choose(W,i,from);
        end
        if ~slot
            continue
        end
        target = map.rackIn(island);
        W.shelf(slot) = i;
    end
    to = find(map.names==target,1);
    tasks(end+1) = struct('kind',kind,'box',i,'destination',to,'fromCell',from,'toCell',map.stops(to,:));
    if numel(tasks)==limit
        break
    end
end
end

function [island,slot] = choose(W,i,from)
map = W.map;
slot = 0;
island = 0;
best = [Inf Inf Inf Inf];
for k = map.blockOrder
    if isfield(W,'fault') && rap.offline(W,"K"+string(k))
        if ~W.heavy(i) || ~W.fault.rescued(map.faultUnits=="K"+string(k))
            continue
        end
    end
    if W.heavy(i) && k~=map.strongIsland
        continue
    end
    positions = find(W.slotIsland==k);
    boxes = W.shelf(positions);
    free = find(boxes==0,1);
    if isempty(free)
        continue
    end
    used = boxes(boxes>0);
    if ~isempty(used) && nnz([W.boxes(used).state]~="Stored")>=map.beltCount
        continue
    end
    if k==map.strongIsland && ~W.heavy(i) && nnz(~W.heavy(used))>=W.lightLimit
        continue
    end
    score = [nnz(W.owner(used)==W.owner(i)) numel(used) map.travel(from,map.intake(k,:)) k];
    different = find(score~=best,1);
    if score(different)<best(different)
        best = score;
        slot = positions(free);
        island = k;
    end
end
end
