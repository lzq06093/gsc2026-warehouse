function auditCartTraffic(map,tr,robots,last)
%AUDITCARTTRAFFIC Reconstruct all four or six occupied cells at every interval.
a = map.express;
path = tr.moves;
need(size(path,2)==9 && all(isfinite(path) & fix(path)==path,'all'),'express motion log');
at = a.dock;
sec = 0;
for j = 1:size(path,1)
    t = path(j,1);
    next = path(j,2:3);
    need(t>=sec && t+a.moveS<=last,'express step time');
    need(sum(abs(next-at))==1,'express jump');
    origin = rectangle(at);
    dest = rectangle(next);
    need(all(next>=min(a.dock,a.out)-[2 0] & next<=max(a.dock,a.out)),'express bounds');
    line = next(2)-at(2);
    need(line==0 || (line==1 && at(1)==a.dock(1)-1) || ...
        (line==-1 && at(1)==a.dock(1)-2),'express direction');
    segment = unique([origin;dest]);
    need(numel(segment)==6 && isequal(segment.',path(j,4:9)),'six swept cells');
    vacant(origin,sec,t);
    vacant(segment,t,t+a.moveS);
    at = next;
    sec = t+a.moveS;
end
need(isequal(at,a.dock),'express return');
vacant(rectangle(at),sec,last);

    function cells = rectangle(xy)
        x = xy(1);
        y = xy(2);
        need(x>0 && y>0 && x<map.width && y<map.height,'express bounds');
        cells = reshape(map.index(y:y+1,x:x+1),[],1);
        need(all(cells>0),'express wall');
    end

    function vacant(indices,first,finish)
        grid = map.cells(indices,:);
        for r = 1:numel(robots)
            p = robots{r}(first+1:finish+1,:);
            need(~any(ismember(p,grid,'rows')),'express collision');
        end
    end
end

function need(ok,why)
if ~ok
    error('rap:TrafficAudit','Invalid traffic evidence: %s.',why);
end
end
