function W = openCart(W,in,opts)
%OPENCART Configure E1 without changing any of the seven robot identities.
if ~isfield(opts,'expressCart')
    return
end
enabled = opts.expressCart;
if ~islogical(enabled) || ~isscalar(enabled) || (enabled && (~isfield(W,'big') || ...
        ~isfield(opts,'priority') || ~opts.priority))
    error('rap:WarehouseInput','Express collection requires priority and the heavy zone.');
end
if ~enabled
    return
end
W.map = rap.expressMap(W.map);
c.eligible = false(size(in));
if isfield(in,'class')
    c.eligible = [in.class]=="urgent";
end
c.selected = false(size(in));
c.complete = false(size(in));
c.collected = false(size(W.boxes));
c.scans = zeros(size(W.boxes));
c.rejectRank = zeros(size(W.boxes));
c.awaiting = strings(1,0);
c.m = 0;
c.p = 0;
c.lift = 0;
c.next = zeros(0,7);
c.stock = zeros(0,6);
c.mode = "dock";
c.target = "";
c.since = NaN;
c.escalated = false;
W.cart = c;
W.cartTrace = struct('moves',zeros(0,9),'claims',zeros(0,2),'cycles',zeros(0,3), ...
    'forced',zeros(1,0),'retries',0);
end
