function err = compareWarehouseTrace(A,B,p)
%COMPAREWAREHOUSETRACE Compare every discrete state and every coordinate on the same grid.
assert(isequal(size(A),size(B)) && size(A,2)==p.agents*5+12*p.robots, ...
    'rap:WarehouseSignal','Trace extent.');
discrete = true(1,size(A,2));
cols = p.agents*5+12*(0:p.robots-1);
discrete(cols+1) = false;
discrete(cols+2) = false;
err = 0;
for k = 1:size(A,2)
    if discrete(k)
        assert(isequal(A(:,k),B(:,k)),'rap:WarehouseDiscrete','Different state at column %d.',k);
    else
        err = max(err,max(abs(A(:,k)-B(:,k))));
    end
end
assert(isfinite(err) && err<=1e-9,'rap:WarehousePosition','Tracking signals disagree.');
end
