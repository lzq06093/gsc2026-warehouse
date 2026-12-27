function W = faultObserve(W,kind,unit,bid,pid,finish)
%FAULTOBSERVE Append the observed start of an action, including later aborts.
item = bid;
if item==""
    item = pid;
end
if unit=="" || any(kind==["Rescue" "CartRetry"])
    return
end
W.faultLog.history(end+1) = struct('timeS',W.timeS,'kind',kind,'unit',unit,'item',item,'finishS',finish,'prefix',numel(W.log));
if item~="" && ~any(kind==["Return" "NewPallet" "Convey"])
    for j = 1:numel(W.faultLog.interrupted)
        old = W.faultLog.interrupted(j);
        if old.delayS<0 && old.item==item
            W.faultLog.interrupted(j).delayS = W.timeS-old.timeS;
        end
    end
end
end
