function a = oversizeScene(result,times)
%OVERSIZESCENE Sample the secondary history without scheduling new actions.
map = result.map;
p = zeros(1,numel(result.items));
status = false(size(p));
waiting = false(size(p));
cursor = 1;
a = repmat(struct('counts',[],'centerMm',0,'load',0,'asks',0,'outside',0,'sent',0, ...
    'manual',0,'map',map),1,numel(times));
for k = 1:numel(times)
    t = times(k);
    while cursor<=size(result.log,1) && result.log(cursor,1)<=t
        row = result.log(cursor,:);
        i = row(3);
        switch row(2)
            case 1
                status(i) = true;
            case 3
                waiting(i) = true;
            case {4,5,8,13,17,18}
                waiting(i) = false;
                p(i) = row(5);
        end
        cursor = cursor+1;
    end
    a(k).counts = arrayfun(@(v) nnz(p==v),1:numel(map.places));
    a(k).centerMm = result.positions(min(t+1,end),4);
    a(k).load = nnz(p==map.cart);
    a(k).asks = nnz(status & p~=map.ret & p~=map.human);
    a(k).outside = nnz(waiting);
    a(k).sent = nnz(p==map.sent);
    a(k).manual = nnz(p==map.human);
end
end
