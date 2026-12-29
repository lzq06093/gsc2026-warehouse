function [d,W,in,opts] = cartSynthetic(row)
%CARTSYNTHETIC Construct only from parcel geometry and the external schedule.
%   Inputs - One synthetic cart scenario.
%   Outputs - Observed history, final warehouse, decoded input and options.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Local identifiers include test:Cart.
[in,opts,plan,choices] = rap.syntheticInputs(row);
a = row.reference;
[d,W] = rap.flowRun(in,opts,plan,choices);
[match,key] = rap.flowCrosscheck(d,a);
d.conditions = rap.flowCondition(d,match);
assert(match,'test:Cart','Case %d differs at %s.',row.index,key);
x = d.report.expressCart;
y = a.report.expressCart;
for key = ["claims" "cycles" "moves"]
    assert(isequal(reshape(x.(key),[],1),reshape(string(y.(key)),[],1)),'test:Cart','Vehicle %s differs.',key);
end
assert(isequal([x.retries x.forced x.collected x.scanS],[y.retries y.forced y.collected y.scanS]));
end
