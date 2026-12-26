function [W,delay] = reserveProblem(W,j,i,why)
%RESERVEPROBLEM Commit the first stable pose at decision time, even mid-recall.
q = W.qStock(j);
b = W.boxes(i);
dims = [b.lengthMm b.widthMm b.heightMm];
list = rap.openSpots(q.geometry,dims,b.allowedRotationsDeg,q.mass,b.weightKg);
delay = 0;
if isempty(list)
    q.number = q.number+1;
    q.geometry = zeros(0,6);
    q.mass = 0;
    delay = W.map.time.swapS;
    list = rap.openSpots(q.geometry,dims,b.allowedRotationsDeg,q.mass,b.weightKg);
    assert(~isempty(list),'rap:WarehouseInput','Problem box cannot fit alone.');
end
q.geometry(end+1,:) = list(1,1:6);
q.mass = q.mass+b.weightKg;
W.qStock(j) = q;
W.qPlan(i) = struct('boxId',b.boxId,'reason',why,'timeS',NaN, ...
    'palletId',string(sprintf('Q%d-P%02d',j,q.number)), ...
    'xyzMm',list(1,1:3),'rotationDeg',list(1,7));
end
