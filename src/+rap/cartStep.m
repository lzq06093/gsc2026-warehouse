function W = cartStep(W)
%CARTSTEP Assign one order, collect one fitting box or send a complete/full deck.
if W.cart.mode=="route"
    W = rap.cartBook(W);
end
if W.cart.mode~="dock" || W.cart.lift
    return
end
door = W.map.bigDoor;
t = W.map.time;
while true
    if ~W.cart.m
        queue = W.priority;
        chosen = find(W.known(queue) & W.cart.eligible(queue) & ~W.cart.selected(queue) & ...
            [W.orders(queue).state]=="Expected",1);
        if isempty(chosen)
            return
        end
        m = queue(chosen);
        W.cart.m = m;
        W.cart.selected(m) = true;
        W.orders(m).state = "Collecting";
        W.cartTrace.claims(end+1,:) = [W.timeS m];
    end
    m = W.cart.m;
    g = W.members{m};
    pending = g(~W.cart.collected(g) & ~W.request(g) & ~W.cart.rejectRank(g) & [W.boxes(g).handoff]=="");
    if isfield(W,'edit')
        pending = pending(~W.edit.kept(pending));
    end
    p = W.cart.p;
    if isempty(pending)
        W.cart.complete(m) = true;
        if isnan(W.orders(m).releaseS)
            W.orders(m).releaseS = W.timeS;
        end
        W.orders(m).state = "Released";
        if ~p
            if isempty(rap.flowRemaining(W,m))
                W.orders(m).state = "Empty";
            end
            W.cart.m = 0;
            continue
        end
    else
        if W.unloading(door)
            return
        end
        candidates = W.arrivalOrder(ismember(W.arrivalOrder,pending) & [W.boxes(W.arrivalOrder).place]==W.map.names(door));
        if isempty(candidates)
            return
        end
        kg = 0;
        pid = W.orders(m).orderId+compose("-P%02d",numel(W.orders(m).palletIds)+1);
        if p
            kg = W.pallets(p).totalWeightKg;
            pid = W.pallets(p).palletId;
        end
        for i = candidates
            b = W.boxes(i);
            list = rap.openSpots(W.cart.stock,[b.lengthMm b.widthMm b.heightMm], ...
                b.allowedRotationsDeg,kg,b.weightKg);
            if ~isempty(list)
                W.cart.next = list(1,:);
                W.cart.lift = i;
                W.unloading(door) = i;
                % Only the first feasible parcel reaches the scanner.
                if W.labels(i)==""
                    duration = t.scanS+t.handleS;
                    W = rap.warehouseEvent(W,W.timeS+duration,"Collect",W.ids(i),pid,W.map.express.id);
                else
                    duration = t.scanS;
                    W = rap.warehouseEvent(W,W.timeS+duration,"Scan",W.ids(i),"","U"+string(door));
                end
                W.doorStats(door).busyS = W.doorStats(door).busyS+duration;
                return
            end
        end
    end
    assert(p>0 && ~isempty(W.pallets(p).boxIds),'rap:WarehouseInput','No position on an empty vehicle.');
    W.pallets(p).state = "Closed";
    W.orders(m).closedS = W.timeS;
    W.cartTrace.cycles(end+1,:) = [W.timeS p ~isempty(pending)];
    W.cart.target = "CartGo";
    W = rap.cartBook(W);
    return
end
end
