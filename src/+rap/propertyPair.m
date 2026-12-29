function facts = propertyPair(kind,value,A,B,reserved)
%PROPERTYPAIR Compare two completed synthetic warehouse histories without dispatch.
%   Inputs - Property name, increment, original and variant histories, extra-slot use.
%   Outputs - Literal and predicted results plus counts and clock totals for inspection.
%   Units - Seconds, integer event and job counts and slot or identifier increments.
%   Errors - PropertyInput, PropertySlot, PropertyClock, PropertyTime, PropertyEvent,
%   PropertyJob, PropertyTrack, PropertyDeck, PropertyRequest, PropertyProblem,
%   PropertyLedger or PropertyReport under the rap namespace.
assert(isstring(kind) && isscalar(kind) && any(kind==["rename" "clock" "spare" "due" "labels"]) && ...
    isscalar(value) && isnumeric(value) && isreal(value) && isfinite(value) && value==fix(value) && value>0 && ...
    islogical(reserved) && isscalar(reserved) && isempty(A.armCalls) && isempty(B.armCalls) && ...
    A.map.layout=="islands" && B.map.layout=="islands" && ...
    (any(kind==["clock" "due"]) || value==1),'rap:PropertyInput','Unexpected synthetic pair.');
a = rap.warehouseReport(A);
b = rap.warehouseReport(B);
before = a;
actual = b;
same = true;
if kind=="rename"
    A = relabel(A);
elseif kind=="clock"
    period = A.map.time.truckS;
    assert(mod(value,period)==0 && period==B.map.time.truckS && ...
        A.map.time.openS==B.map.time.openS,'rap:PropertyClock','Shift must be whole truck periods.');
    same = isequal([A.log.timeS]+value,[B.log.timeS]) && isequal([A.log.eventId],[B.log.eventId]);
    [B,b] = relative(B,b,value);
elseif kind=="spare"
    assert(A.slotCount+1==B.slotCount && B.slotCount<=numel(B.map.slots) && ~reserved && ...
        ~any([B.log.place]==B.map.slots(B.slotCount).slotId),'rap:PropertySlot','Slot must stay unused.');
elseif kind=="due"
    for j = 1:numel(a.orders)
        a.orders(j).dueS = a.orders(j).dueS+value;
        if isfinite(a.orders(j).shippedS)
            a.orders(j).lateS = max(0,a.orders(j).shippedS-a.orders(j).dueS);
        end
    end
end
assert(isequaln(A.log,B.log),'rap:PropertyEvent','Ordered events differ.');
assert(isequaln(A.jobs,B.jobs),'rap:PropertyJob','Transport jobs differ.');
assert(isequaln(A.paths,B.paths),'rap:PropertyTrack','Position histories differ.');
assert(isequaln(A.deckLog,B.deckLog),'rap:PropertyDeck','Deck revision changed.');
assert(isequaln(A.requests,B.requests),'rap:PropertyRequest','Request differs.');
assert(isequaln(A.problems,B.problems),'rap:PropertyProblem','Problem-carton history differs.');
assert(isequaln(A.boxes,B.boxes) && isequaln(A.pallets,B.pallets) && isequal(A.ids,B.ids), ...
    'rap:PropertyLedger','Final ledgers differ.');
assert(isequaln(a,b),'rap:PropertyReport','Summary differs.');
facts = [double(same) 1 before.events actual.events before.jobs actual.jobs before.endS actual.endS ...
    sum([before.orders.lateS],'omitnan') sum([actual.orders.lateS],'omitnan') ...
    numel(A.requests) numel(A.problems) sum([before.rackArms.shelved])];
end

function w = relabel(w)
% Use original physical order, rotating references into the next numeric label.
old = w.ids;
for index = w.members
    positions = index{1};
    w.ids(positions) = old(positions([2:end 1]));
end
for j = 1:numel(old)
    w.boxes(j).boxId = w.ids(j);
end
for tag = ["log" "jobs" "requests" "problems"]
    items = w.(tag);
    for j = 1:numel(items)
        key = items(j).boxId;
        if key~=""
            items(j).boxId = w.ids(old==key);
        end
    end
    w.(tag) = items;
end
for j = 1:numel(w.deckLog)
    for k = 1:numel(w.deckLog(j).boxes)
        key = w.deckLog(j).boxes(k).boxId;
        w.deckLog(j).boxes(k).boxId = w.ids(old==key);
    end
end
for j = 1:numel(w.pallets)
    keys = w.pallets(j).boxIds;
    [ok,index] = ismember(keys,old);
    assert(all(ok),'rap:PropertyLedger','Unknown pallet member.');
    w.pallets(j).boxIds = reshape(w.ids(index),size(keys));
end
end

function [w,r] = relative(w,r,delta)
% Account for the extra complete cycles before the first external event.
period = w.map.time.truckS;
n = delta/period;
count = 2*n;
assert(count<numel(w.log) && w.timeS>=delta,'rap:PropertyTime','Missing leading cycles.');
startID = numel(w.ids)+numel(w.orders)+1;
lastID = startID+2*size(w.stops,1)+numel(w.requests);
prefix = w.log(1:count);
seq = [startID lastID+(1:count-1)];
closing = period*(1:n);
times = reshape([closing-w.map.time.openS;closing],1,[]);
assert(isequal([prefix.timeS],times) && all([prefix.type]=="TaskCompletion") && ...
    isequal([prefix.kind],repmat(["TruckReady" "Depart"],1,n)) && ...
    isequal([prefix.eventId],"ev-"+compose("%06d",seq)) && ...
    all([prefix.boxId prefix.orderId prefix.palletId prefix.robotId prefix.place]=="") && ...
    all([prefix.outcome]=="done"),'rap:PropertyClock','Leading calendar differs.');
w.log(1:count) = [];
for k = 1:numel(w.log)
    e = w.log(k);
    id = str2double(extractAfter(e.eventId,3));
    assert(isfinite(id) && id>0 && id==fix(id) && e.eventId=="ev-"+compose("%06d",id), ...
        'rap:PropertyClock','Malformed event identifier.');
    if id==lastID+count
        id = startID;
    elseif id>lastID+count
        id = id-count;
    else
        assert(id<=lastID && id~=startID,'rap:PropertyClock','Unexpected queued identifier.');
    end
    w.log(k).eventId = "ev-"+compose("%06d",id);
    w.log(k).timeS = e.timeS-delta;
end
for j = 1:numel(w.paths)
    path = w.paths{j};
    assert(size(path,1)>delta && all(path(1:delta+1,:)==w.map.robots(j,:),'all'), ...
        'rap:PropertyTrack','Vehicle active during initial idle cycles.');
    w.paths{j} = path(delta+1:end,:);
end
for j = 1:numel(w.jobs)
    w.jobs(j).assignedS = w.jobs(j).assignedS-delta;
    w.jobs(j).pickedS = w.jobs(j).pickedS-delta;
    w.jobs(j).droppedS = w.jobs(j).droppedS-delta;
end
for j = 1:numel(w.requests)
    w.requests(j).timeS = w.requests(j).timeS-delta;
    w.requests(j).endedS = w.requests(j).endedS-delta;
end
for j = 1:numel(w.deckLog)
    w.deckLog(j).timeS = w.deckLog(j).timeS-delta;
end
for j = 1:numel(w.problems)
    w.problems(j).timeS = w.problems(j).timeS-delta;
end
r.endS = r.endS-delta;
r.events = r.events-count;
for j = 1:numel(r.orders)
    for name = ["dueS" "releaseS" "closedS" "shippedS"]
        r.orders(j).(name) = r.orders(j).(name)-delta;
    end
end
end
