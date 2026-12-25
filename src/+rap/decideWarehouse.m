function W = decideWarehouse(W)
%DECIDEWAREHOUSE Assign lanes, the packing arm and finally all free robots.
t = W.map.time;
while any(W.lanes == 0)
    if isempty(W.waiting)
        ready = 0;
        for m = W.priority
            if W.known(m) && W.orders(m).state == "Expected" && all([W.boxes(W.members{m}).arrived])
                ready = m;
                break
            end
        end
        if ready == 0
            break
        end
        W = releaseOrder(W,ready);
        if isempty(W.waiting)
            continue
        end
    end
    W.lanes(find(W.lanes == 0,1)) = W.waiting(1);
    W.waiting(1) = [];
end
% Pallet indices are assigned in the same FIFO order as lane admissions.
active = sort(W.lanes(W.lanes > 0));
if ~W.armBusy && ~isempty(active)
    p = active(1);
    i = W.sequence{p}(numel(W.pallets(p).boxIds)+1);
    if W.boxes(i).state == "Staged"
        W.armBusy = true;
        W = rap.warehouseEvent(W,W.timeS+t.placeS,"Place",W.ids(i),W.pallets(p).palletId);
    end
end
if all(W.robotJobs)
    return
end
for p = active
    lane = find(W.lanes == p);
    filled = numel(W.pallets(p).boxIds);
    sequence = W.sequence{p};
    for i = sequence(filled+1:min(filled+6,numel(sequence)))
        if W.assigned(i) || ~(W.boxes(i).state == "Stored" || startsWith(W.boxes(i).place,"IN-"))
            continue
        end
        positions = (lane-1)*6+(1:6);
        spot = positions(find(W.feed(positions)==0,1));
        W.feed(spot) = i;
        W = assign(W,"Supply",i,2+numel(W.shelf)+spot);
        if all(W.robotJobs)
            return
        end
    end
end
available = W.arrivalOrder(W.assigned(W.arrivalOrder) == 0);
if isempty(available)
    return
end
incoming = available(startsWith([W.boxes(available).place],"IN-"));
if isempty(incoming)
    return
end
reject = [W.boxes(incoming).handoff] ~= "";
for i = incoming(reject)
    W = assign(W,"Reject",i,numel(W.map.names));
    if all(W.robotJobs)
        return
    end
end
for i = incoming(~reject)
    if W.orders(W.owner(i)).state ~= "Expected"
        continue
    end
    slot = rap.chooseSlot(W,i);
    if slot == 0
        continue
    end
    W.shelf(slot) = i;
    W = assign(W,"Store",i,2+slot);
    if all(W.robotJobs)
        return
    end
end
end

function W = releaseOrder(W,m)
W.orders(m).releaseS = W.timeS;
idx = W.members{m};
idx = idx([W.boxes(idx).handoff] == "");
if isempty(idx)
    W.orders(m).state = "Empty";
    return
end
order = W.headers(m);
order.boxes = W.boxes(idx);
plan = W.planner(order);
rap.makeLedger(order,plan);
if numel(plan.pallets) > floor(W.map.time.openS/W.map.time.loadS)
    error('rap:TruckCapacity','An order cannot be split across departures.');
end
W.plans{m} = plan;
W.orders(m).state = "Released";
W.orders(m).palletIds = [plan.pallets.palletId];
for a = plan.placements
    i = find(W.ids == a.boxId,1);
    W.xyz(i,:) = a.xyzMm;
    W.rotation(i) = a.rotationDeg;
end
for deck = plan.pallets
    p = numel(W.pallets)+1;
    [~,W.sequence{p}] = ismember(deck.boxIds,W.ids);
    W.waiting(end+1) = p;
    W.outbound(p) = false;
    W.pallets(p) = struct('palletId',deck.palletId,'orderId',deck.orderId,'state',"Open", ...
        'boxIds',strings(1,0),'totalWeightKg',0,'topMm',0);
end
end

function W = assign(W,kind,i,destination)
map = W.map;
source = W.boxes(i).place;
from = map.stops(map.names == source,:);
to = map.stops(destination,:);
free = find(W.robotJobs == 0);
travel = zeros(size(free));
for j = 1:numel(free)
    travel(j) = map.travel(W.robotCells(free(j),:),from);
end
[distance,first] = min(travel);
robot = free(first);
W.jobs(end+1) = struct('kind',kind,'robot',robot,'boxId',W.ids(i), ...
    'fromCell',from,'toCell',to,'assignedS',W.timeS,'pickedS',NaN,'droppedS',NaN, ...
    'fromPlace',source,'toPlace',map.names(destination));
W.robotJobs(robot) = numel(W.jobs);
W.assigned(i) = numel(W.jobs);
at = W.timeS+map.time.cellS*distance+map.time.pickS;
W = rap.warehouseEvent(W,at,"Pick",W.ids(i),"","R"+string(robot));
end
