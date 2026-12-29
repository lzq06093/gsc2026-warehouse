function [d,w] = stallCase(row,source)
%STALLCASE Run only from the supplied input and optional tuning prefix.
%   Inputs - Scenario control and optional approved prefix.
%   Outputs - Observed stall-search evidence and warehouse state.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Local identifiers include test:Stall.
if string(row.family)=="large"
    assert(nargin==2 && numel(source)==50 && numel(row.ranks)==5 && all(ismember(row.ranks,1:50)));
    cursor = 0;
    for j = 1:numel(row.ranks)
        b = source(row.ranks(j)).boxes;
        count = numel(b);
        a = row.inputArrival(cursor+(1:count));
        row.orders(j).boxes = [[b.lengthMm].' [b.widthMm].' [b.heightMm].' [b.weightKg].' a(:)];
        cursor = cursor+count;
    end
end
[d,w,in] = rap.changeSynthetic(row);
d.progress = rap.progressReport(w);
d.proof = rap.progressChecks(w);
if ~isempty(row.side)
    extra = row.side(:).';
    for k = 1:numel(extra)
        if isempty(extra(k).recallS)
            extra(k).recallS = NaN;
        end
    end
    result = rap.oversizeCollect(w,in,extra);
    d.side = struct('log',result.log,'items',result.summary,'legs',result.legs, ...
        'endS',result.endS,'busyS',result.busyS);
    assert(isequal(row.reference.side.log,result.log),'test:Stall','Oversize event history.');
end
if string(row.family)=="opposed"
    d.opposing = rap.opposingRoutes(w.map,row.seed);
    r = row.reference.opposing;
    assert(isequal(d.opposing.positions,r.positions) && isequal(d.opposing.times(:),r.times(:)) && ...
        isequal(d.opposing.paths(:),string(r.paths(:))),'test:Stall','Opposing paths differ.');
end
end
