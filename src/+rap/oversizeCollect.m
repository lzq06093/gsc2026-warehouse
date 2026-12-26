function side = oversizeCollect(W,inbound,items)
%OVERSIZECOLLECT Route screened stock once, leaving the ordinary log intact.
m = rap.oversizeMap();
items = rap.oversizeInput(items,m);
if any(ismember(string({items.itemId}),W.ids))
    error('rap:OversizeInput','Item ID already belongs to the ordinary ledger.');
end
eligible = [W.log.type]=="BoxArrival" & ismember([W.log.outcome],["size" "weight" "bigArm"]);
sent = strings(1,0);
for event = W.log(eligible)
    i = find(W.ids==event.boxId,1);
    b = W.boxes(i);
    owner = inbound(W.owner(i));
    request = [W.log.type]=="RecallRequest" & [W.log.boxId]==event.boxId;
    at = NaN;
    if any(request)
        at = min([W.log(request).timeS]);
    end
    item = struct('itemId',b.boxId,'orderId',b.orderId,'lengthMm',b.lengthMm, ...
        'widthMm',b.widthMm,'heightMm',b.heightMm,'weightKg',b.weightKg,'arrivalS',event.timeS, ...
        'dueS',owner.dueS,'knownS',owner.knownS,'recallS',at);
    sent(end+1) = b.boxId;
    items(end+1) = item;
end
side = rap.runOversize(items,m);
side.sentAsItem = sent;
side.combinedEndS = max(W.timeS,side.endS);
issues = rap.auditOversize(items,m,side,string({W.log(eligible).boxId}));
assert(isempty(issues),'rap:OversizeAudit','%s',join(issues));
end
