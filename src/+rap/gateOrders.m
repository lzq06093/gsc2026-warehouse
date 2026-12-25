function orders = gateOrders(count)
%GATEORDERS Materialize only the requested gate prefix in memory.
persistent compact gate cached
validateattributes(count,{'numeric'},{'real','finite','scalar','integer','>=',1,'<=',200});
if isempty(compact)
    root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
    file = fullfile(fileparts(root),'p1_data','bed-bpp_v1.json');
    timer = tic;
    data = rap.loadBedBpp(file,78279099);
    if toc(timer) > 600
        error('rap:ReadTimeout','Read exceeded ten minutes.');
    end
    groups = rap.splitOrders(data);
    gate = groups.gate1;
    cached = struct([]);
    compact = data;
end
for k = numel(cached)+1:count
    order = rap.makeOrder(compact,gate.orderId(k),gate.shuffledIndex(k),0.03);
    if isempty(cached)
        cached = order;
    else
        cached(k) = order;
    end
end
orders = cached(1:count);
end
