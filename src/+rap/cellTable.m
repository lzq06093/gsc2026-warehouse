function T = cellTable(station,steps)
%CELLTABLE Convert checked waypoints into rest-to-rest segments.
% A synthetic label also permits offline reproduction of the three input paths.
if isstring(steps) && isscalar(steps)
    steps = examples(station,steps);
end
p = rap.cellTiming();
d = station.arm.dMm;
geometry = [station.baseMm d([1 4:6]) -station.arm.aMm(2:3)];
data = zeros(1000,33);
index = zeros(1000,1);
names = strings(1000,1);
n = 0;
for i = 1:numel(steps)
    if isempty(steps(i).plan)
        continue
    end
    for leg = steps(i).plan.legs
        q = leg.qDeg;
        vertical = leg.kind == "line";
        if vertical
            q = q([1 end],:);
        end
        for j = 2:size(q,1)
            a = q(j-1,:);
            b = q(j,:);
            start = flange(station,a);
            finish = flange(station,b);
            if vertical
                length = abs(finish(3)-start(3));
                v = p.lineSpeed;
                accel = p.lineAccel;
            else
                length = max(abs(b-a));
                v = p.jointSpeed;
                accel = p.jointAccel;
            end
            if length <= 1e-9
                continue
            end
            if length <= v^2/accel
                duration = 2*sqrt(length/accel);
            else
                duration = length/v+v/accel;
            end
            after = double(leg.name == "descend")+2*double(leg.name == "lower");
            n = n+1;
            if n > 1000
                error('rap:CellCapacity','More than 1000 nonzero segments.');
            end
            data(n,:) = [a b vertical length duration after 0 v accel ...
                start finish(3) a(1)-90-a(6) geometry];
            index(n) = i;
            names(n) = leg.name;
        end
    end
end
if n == 0
    error('rap:EmptyMotion','No nonzero segments.');
end
data(n,17) = 1;
added = 0;
if isfield(steps,'kind')
    added = nnz([steps.kind] == "NewPallet");
end
T = struct('data',data(1:n,:),'step',index(1:n),'leg',names(1:n),'added',added);
end

function xyz = flange(s,q)
frames = rap.armForward(s.arm,q);
xyz = s.baseMm+frames(1:3,4,7).';
end

function steps = examples(s,key)
assert(ismember(key,["A" "H" "R"]),'rap:CellCase','Unknown synthetic input.');
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
inputs = jsondecode(fileread(fullfile(root,'tests','fixtures','new_pallet_expected.json'),Encoding="UTF-8"));
ref = inputs.(key);
r = ref.rows;
n = size(r,1);
data = struct('orderId',"SYN",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Synthetic",'articleIndex',ones(n,1),'dimensionsMm',r(:,4:6),'weightKg',r(:,7));
order = rap.makeOrder(data,"SYN",1,0.03);
ids = [order.boxes.boxId];
for i = 1:n
    placements(i) = struct('boxId',ids(i),'palletId',"SYN-P01",'sequence',i, ...
        'xyzMm',r(i,1:3),'rotationDeg',0);
end
pallet = struct('palletId',"SYN-P01",'orderId',"SYN",'state',"Closed",'boxIds',ids, ...
    'totalWeightKg',sum(r(:,7)),'topMm',max(r(:,3)+r(:,6)));
L = rap.makeLedger(order,struct('placements',placements,'pallets',pallet));
L = rap.applyEvent(L,struct('eventId',"ev-000001",'timeS',0,'type',"RecallRequest", ...
    'payload',struct('boxId',ids(ref.requests(1)))));
[~,steps] = rap.runRecall(s,L);
assert(steps(end).kind == "Close",'rap:CellCase','Synthetic plan incomplete.');
end
