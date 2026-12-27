function W = batteryQueue(W)
%BATTERYQUEUE Release completed sessions and fill slots after the event batch.
z = W.power;
gone = false(size(z.level));
if isfield(W,'fault')
    gone = W.map.withdrawn;
end
W.batteryLog.snapshots(end+1,:) = [W.timeS z.level];
cfg = W.map.battery;
for r = find(z.forced & (gone | z.level>=cfg.high))
    why = "ready";
    if gone(r)
        why = "retired";
    end
    W.batteryLog.ready(end+1) = string(W.timeS)+"|R"+r+"|"+why;
    z.forced(r) = false;
end
candidates = find(~z.forced & ~gone & (z.level<=cfg.floor | (z.warned & ~W.robotJobs)));
[~,ix] = sortrows([z.level(candidates).' candidates.']);
for r = reshape(candidates(ix),1,[])
    if z.level(r)<=cfg.floor
        why = "floor";
    elseif nnz(z.forced)<cfg.together
        why = "low";
    else
        break
    end
    z.forced(r) = true;
    W.batteryLog.holds(end+1) = string(W.timeS)+"|R"+r+"|"+why;
end
W.power = z;
end
