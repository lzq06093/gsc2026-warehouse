function group = flowRemaining(W,m)
%FLOWREMAINING Decks that can still ship, in permanent number order.
if isempty(W.pallets)
    group = zeros(1,0);
    return
end
group = find([W.pallets.orderId]==W.orders(m).orderId & ~W.cancelled & ...
    ~[W.pallets.needsHuman] & [W.pallets.state]~="Shipped");
end
