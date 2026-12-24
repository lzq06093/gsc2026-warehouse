function plan = packOrder(order, sequence, weights)
%PACKORDER Produce section 6.5 records for one complete, prescribed loading order.
issues = rap.validateOrder(order);
if ~isempty(issues)
    error('rap:InvalidOrder','%s',strjoin(issues,newline));
end
if nargin < 3
    weights = [0 0];
end
boxes = order.boxes;
n = numel(boxes);
if ~isnumeric(sequence) || ~isreal(sequence) || ~isvector(sequence) || ...
        ~isequal(sort(double(sequence(:))).',1:n)
    error('rap:LoadingOrder','Expected a permutation of the box indices 1 through %d.',n);
end
for i = 1:n
    b = boxes(i);
    rows = rap.candidates(zeros(0,6),[b.lengthMm b.widthMm b.heightMm], ...
        b.allowedRotationsDeg,0,b.weightKg);
    if isempty(rows)
        error('rap:BoxTooLarge','Box %s cannot fit on an empty pallet.',b.boxId);
    end
end
placement = struct('boxId',"",'palletId',"",'sequence',0,'xyzMm',zeros(1,3),'rotationDeg',0);
pallet = struct('palletId',"",'orderId',order.orderId,'state',"Closed", ...
    'boxIds',strings(1,0),'totalWeightKg',0,'topMm',0);
placements = repmat(placement,1,n);
pallets = repmat(pallet,1,n);
remaining = double(sequence(:));
count = 0;
offset = 0;
while ~isempty(remaining)
    [placed,angles,indices,remaining] = rap.packPallet(boxes,remaining,weights);
    if isempty(indices)
        error('rap:BoxTooLarge','Box %s cannot start a pallet.',boxes(remaining(1)).boxId);
    end
    count = count+1;
    id = order.orderId + string(sprintf('-P%02d',count));
    ids = strings(1,numel(indices));
    total = 0;
    for j = 1:numel(indices)
        b = boxes(indices(j));
        ids(j) = b.boxId;
        total = total+b.weightKg;
        placements(offset+j) = struct('boxId',b.boxId,'palletId',id, ...
            'sequence',j,'xyzMm',placed(j,1:3),'rotationDeg',angles(j));
    end
    offset = offset+numel(indices);
    pallets(count) = struct('palletId',id,'orderId',order.orderId,'state',"Closed", ...
        'boxIds',ids,'totalWeightKg',total,'topMm',max(placed(:,3)+placed(:,6)));
end
plan = struct('placements',placements,'pallets',pallets(1:count));
end
