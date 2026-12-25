function [c,steps] = runRecall(station,ledger)
%RUNRECALL Run the same step function until idle or a final rejection.
if nargin ~= 2
    error('rap:CellInput','Expected a station and a ledger.');
end
c = rap.openCell(station,ledger);
for k = 1:500
    [c,item] = rap.stepRecall(station,c);
    if k == 1
        steps = repmat(item,1,0);
    end
    if item.kind == "Idle"
        return
    end
    steps(end+1) = item;
    if item.kind == "Handover"
        return
    end
end
error('rap:RecallLimit','Automatic recall did not stop within 500 steps.');
end
