function order = makeOrder(orders, orderId, shuffledIndex, meanRate)
%MAKEORDER Materialize exactly one compact order with synthetic recall probabilities.
if ischar(orderId) && isrow(orderId)
    orderId = string(orderId);
end
if ~isstring(orderId) || ~isscalar(orderId) || ismissing(orderId)
    error('rap:UnknownOrder','Expected one order ID.');
end
index = find(orders.orderId == orderId);
if numel(index) ~= 1
    error('rap:UnknownOrder','The ID must match exactly one order.');
end
validateattributes(shuffledIndex,{'numeric'},{'real','finite','scalar','integer','positive'});
c = rap.config();
n = orders.boxCount(index);
seed = 100000 + double(shuffledIndex);
[probability,high] = rap.assignRecall(n,meanRate,seed);
destination = orders.destination(index);
unknown = string(missing);
blank = struct('boxId',"",'orderId',orderId,'sellerId',unknown,'productId',"", ...
    'lotId',unknown,'destination',destination,'storageConditions',unknown, ...
    'robotId',unknown,'palletId',unknown,'lengthMm',NaN,'widthMm',NaN, ...
    'heightMm',NaN,'weightKg',NaN,'allowedRotationsDeg',c.horizontalRotationsDeg, ...
    'deadlineS',NaN,'maxLoadKg',NaN,'recallProbability',NaN,'isHighRisk',false, ...
    'isSyntheticRecall',true,'state',"Received",'recallState',"None",'positionMm',NaN(1,3), ...
    'fragile',false(0,0),'fragileUnknown',true,'uprightOnly',false(0,0), ...
    'uprightOnlyUnknown',true,'valuable',false(0,0),'valuableUnknown',true);
boxes = repmat(blank,1,n);
for seq = 1:n
    row = orders.firstBox(index)+seq-1;
    boxes(seq).boxId = orderId + "-" + string(sprintf('%03d',seq));
    boxes(seq).productId = orders.articles(orders.articleIndex(row));
    boxes(seq).lengthMm = orders.dimensionsMm(row,1);
    boxes(seq).widthMm = orders.dimensionsMm(row,2);
    boxes(seq).heightMm = orders.dimensionsMm(row,3);
    boxes(seq).weightKg = orders.weightKg(row);
    boxes(seq).recallProbability = probability(seq);
    boxes(seq).isHighRisk = high(seq);
end
order = struct('orderId',orderId,'destination',destination,'schemaVersion',c.schemaVersion,'boxes',boxes);
end
