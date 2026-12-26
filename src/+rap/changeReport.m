function out = changeReport(W)
%CHANGEREPORT Separate inventory, physical dropped returns and actual requests.
records = strings(1,numel(W.changeLog));
for i = 1:numel(records)
    x = W.changeLog(i);
    records(i) = join([string(x.timeS) x.orderId x.kind x.value x.outcome],"|");
end
kept = sort(W.ids(W.edit.kept & [W.boxes.state]=="Stored"));
back = sort(W.ids(W.edit.removed & [W.boxes.state]=="Returned"));
cancelled = [W.orders(W.edit.cancelled).orderId];
out = struct('records',records,'kept',kept,'dropped',back,'keptCount',numel(kept), ...
    'droppedCount',numel(back),'classes',W.edit.classes,'cancelled',reshape(string(cancelled),1,[]));
end
