function W = heavyFill(W,release)
%HEAVYFILL Release more work only if a free lane has no eligible waiting deck.
for lane = find(W.lanes==0)
    if isfield(W,'fault') && rap.offline(W,"A"+string(lane))
        continue
    end
    while true
        [~,m] = ismember(string({W.pallets(W.waiting).orderId}),[W.orders.orderId]);
        special = W.heavyOrders(m);
        at = find(~special,1);
        if lane==W.map.bigLane && any(special)
            at = find(special,1);
        end
        if ~isempty(at)
            p = W.waiting(at);
            W.lanes(lane) = p;
            W.waiting(at) = [];
            W.admissions(end+1) = p;
            W.admitLog(end+1,:) = [W.timeS lane p numel(W.deckLog)];
            break
        end
        ready = 0;
        for k = W.priority
            if ~W.known(k) || W.orders(k).state~="Expected"
                continue
            end
            g = W.members{k};
            pending = ~[W.boxes(g).arrived] | startsWith([W.boxes(g).place],"IN-");
            if all(~pending | W.request(g)>0)
                ready = k;
                break
            end
        end
        if ready==0
            break
        end
        W = release(W,ready);
    end
end
end
