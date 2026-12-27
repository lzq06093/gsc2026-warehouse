function [W,retry] = batteryReserve(W,tasks,robots)
%BATTERYRESERVE Reject infeasible assignments before committing any route.
m = W.map;
retry = false;
for k = 1:numel(tasks)
    r = robots(k);
    a = tasks(k).fromCell;
    b = tasks(k).toCell;
    hops = m.travel(W.robotCells(r,:),a)+m.travel(a,b)+m.travel(b,m.robots(r,:));
    after = W.power.level(r)-hops*m.time.cellS-m.time.pickS-m.time.dropS;
    if 2*after>=m.battery.floor
        continue
    end
    W.power.forced(r) = true;
    W.batteryLog.denials(end+1,:) = [W.timeS r a b];
    W.batteryLog.holds(end+1) = string(W.timeS)+"|R"+r+"|reserve";
    % Return every speculative storage claim from this uncommitted batch.
    for job = tasks
        if job.kind=="Store" && ~(isfield(W,'fault') && W.fault.reserve(job.box))
            W.shelf(W.shelf==job.box) = 0;
        end
    end
    retry = true;
    return
end
end
