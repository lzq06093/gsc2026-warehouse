function auditDeckGeometry(poses,boxes,ids,key)
% Rebuild physical contact from the bottom up, independently of pose choice.
if isempty(poses)
    return
end
[ok,index] = ismember([poses.boxId],ids);
need(all(ok) && numel(unique(index))==numel(index) && all([boxes(index).orderId]==key),'deck IDs');
c = rap.config();
stock = zeros(0,6);
polys = cell(0,1);
mass = 0;
for k = 1:numel(poses)
    b = boxes(index(k));
    dims = [b.lengthMm b.widthMm b.heightMm];
    rot = poses(k).rotationDeg;
    need(ismember(rot,b.allowedRotationsDeg),'rotation');
    if rot==90
        dims = dims([2 1 3]);
    end
    pos = poses(k).xyzMm;
    mass = mass+b.weightKg;
    need(all(pos>=0) && all(pos+dims<=[c.palletSizeMm c.maxHeightMm]) && mass<=c.maxWeightKg,'bounds');
    under = all(stock(:,1:2)<pos(1:2)+dims(1:2) & stock(:,1:2)+stock(:,4:5)>pos(1:2),2);
    need(pos(3)==max([0;stock(under,3)+stock(under,6)]),'nonvertical insertion or overlap');
    [poly,~,stable] = rap.supportPolygon(stock,polys,[pos dims]);
    need(stable,'support or balance');
    stock(k,:) = [pos dims];
    polys{k,1} = poly;
end
end

function need(ok,reason)
if ~ok
    error('rap:FlowAudit','Invalid recall evidence: %s.',reason);
end
end
