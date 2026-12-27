function [W,e] = applyChange(W,e,ix)
%APPLYCHANGE Decide from the physical owner at the exact dispatch second.
x = W.map.changes(ix);
m = find([W.orders.orderId]==x.orderId,1);
e.orderId = x.orderId;
g = W.members{m};
if any(x.kind==["due" "class"])
    why = "applied";
    if W.edit.cancelled(m)
        why = "already";
    elseif any(W.orders(m).state==["Loading" "Shipped"]) || W.departures(m)>0
        why = "tooLate";
    elseif x.kind=="due"
        W.orders(m).dueS = double(x.value);
        if W.edit.classes(m)=="timed"
            W.levels(m) = 2;
        end
    else
        if x.value~="timed" || W.edit.classes(m)~="timed"
            W.levels(m) = find(["urgent" "timed" "official" "normal"]==x.value);
        end
        W.edit.classes(m) = x.value;
        if isfield(W,'cart') && ~W.cart.selected(m)
            current = [W.boxes(g).place];
            W.cart.eligible(m) = x.value=="urgent" && ~any(ismember(W.unloading,g)) && ...
                all(current=="" | current==W.map.names(W.map.bigDoor) | [W.boxes(g).handoff]~="");
        end
    end
    W = rap.priorityOrder(W);
    W = record(W,x,string(x.value),why);
    e.outcome = why;
    return
end
ids = g;
if x.kind=="drop"
    [~,ids] = ismember(x.value,W.ids);
end
outcome = strings(size(ids));
for j = 1:numel(ids)
    i = ids(j);
    b = W.boxes(i);
    if W.request(i) || W.edit.kept(i) || W.qPlan(i).reason~="" || b.place=="HOLD"
        why = "already";
    elseif any(b.state==["Loaded" "Shipped"])
        why = "tooLate";
    elseif ~b.arrived || startsWith(b.place,"IN-") || ismember(b.place,W.map.belts) || ...
            ismember(b.place,W.map.rackIn) || (b.state=="Stored" && ~W.retrieving(i)) || ...
            (W.assigned(i)>0 && W.jobs(W.assigned(i)).kind=="Store")
        why = "kept";
        W.edit.kept(i) = true;
        W.edit.prune(end+1) = i;
        W = retain(W,i);
    else
        why = "returned";
        W.edit.removed(i) = true;
        W.requests(end+1) = struct('boxId',b.boxId,'timeS',W.timeS,'stage',"dropped", ...
            'state',"Requested",'endedS',NaN,'deferred',false);
        W.request(i) = numel(W.requests);
    end
    outcome(j) = why;
    W = record(W,x,b.boxId,why);
end
e.outcome = join(outcome,",");
if all(W.edit.kept(g) | W.request(g)>0 | [W.qPlan(g).reason]~="" | [W.boxes(g).place]=="HOLD") && ...
        W.departures(m)==0 && ~any([W.boxes(g).state]=="Loaded")
    W.edit.cancelled(m) = true;
    W.orders(m).state = "Cancelled";
    if isnan(W.orders(m).releaseS)
        W.orders(m).releaseS = W.timeS;
    end
end
end

function W = record(W,x,value,why)
W.changeLog(end+1) = struct('timeS',W.timeS,'orderId',x.orderId,'kind',x.kind,'value',value,'outcome',why);
end

function W = retain(W,i)
% Keep an inbound parcel at the facility, without cancelling physical storage.
if W.retrieving(i) && any(W.boxes(i).place==W.map.rackIn)
    j = find(arrayfun(@(v) v.type=="TaskCompletion" && v.payload.kind=="Retrieve" && ...
        v.payload.boxId==W.ids(i),W.events),1);
    assert(~isempty(j));
    W.events(j).payload.kind = "Shelve";
    W.events(j).payload.putAway = true;
    W.retrieving(i) = false;
end
j = W.assigned(i);
if ~j || W.jobs(j).kind~="Supply"
    return
end
assert(isnan(W.jobs(j).pickedS) && any(W.boxes(i).place==W.map.belts));
r = W.jobs(j).robot;
pick = arrayfun(@(v) v.type=="TaskCompletion" && v.payload.kind=="Pick" && ...
    v.payload.boxId==W.ids(i),W.events);
W.events(pick) = [];
if isfield(W,'power')
    W = rap.batteryCancel(W,j);
end
W.jobs(j) = [];
W.assigned(i) = 0;
W.robotJobs(r) = 0;
W.assigned(W.assigned>j) = W.assigned(W.assigned>j)-1;
W.robotJobs(W.robotJobs>j) = W.robotJobs(W.robotJobs>j)-1;
W.pickDue(r) = NaN;
W.dropDue(r) = NaN;
W.resetRoutes = true;
end
