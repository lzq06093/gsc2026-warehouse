function facts = demoAudit(d,input)
%DEMOAUDIT Reconcile a completed synthetic floor trace with its external script.
%   Inputs - Observed floor history and synthetic case.
%   Outputs - Recall end, last seal, departure and final carton counts.
%   Units - counts and model seconds.
%   Errors - Local identifiers include demo:Audit.
[agrees,field] = rap.flowCrosscheck(d,input.reference);
assert(agrees && all(rap.faultCondition(d,agrees)),'demo:Audit','Check floor replay at %s.',field);
r = d.requests;
e = input.outages;
sent = nnz(d.states=="Shipped");
back = nnz(d.states=="Returned");
assert(isscalar(r) && isscalar(e) && e.startS<=r.timeS && r.timeS<e.startS+e.lengthS && ...
    r.state=="Completed" && sent+back==numel(d.ids) && back==1 && ...
    d.states(d.ids==r.boxId)=="Returned",'demo:Audit','Expected a recall during one vehicle outage.');
orders = d.report.orders;
ref = input.reference.report.orders;
assert(isequal([orders.closedS],[ref.closedS]) && isequal([orders.shippedS],[ref.shippedS]) && ...
    isequal([orders.shipped],[ref.shipped]) && sent==sum([orders.shipped]), ...
    'demo:Audit','Shipment counts or model clocks changed.');
facts = struct('returnS',r.endedS,'sealS',max([orders.closedS]),'shipS',max([orders.shippedS]), ...
    'sent',sent,'back',back);
end
