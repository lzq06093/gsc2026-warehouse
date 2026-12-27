function auditCartTraffic(map,tr,robots,last)
%AUDITCARTTRAFFIC Reconstruct all four or six occupied cells at every interval.
a = map.express;
path = tr.moves;
need(size(path,2)==9 && all(isfinite(path) & fix(path)==path,'all'),'express motion log');
at = a.dock;
retired = isfield(map,'endCart') && isfinite(map.endCart);
if retired
    last = min(last,map.endCart);
end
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
    if isfield(map,'outages')
        for block = map.closures
            if t>=block.startS && t<block.startS+block.lengthS
                entered = map.cells(setdiff(dest,origin),:);
                need(~any(ismember(entered,block.cells,'rows')),'cart entry into closure');
            end
        end
        for row = map.outages
            if row.unit==a.id
                need(t+a.moveS<=row.startS || t>=row.startS+row.lengthS,'cart outage travel');
            end
        end
    end
    need(numel(segment)==6 && isequal(segment.',path(j,4:9)),'six swept cells');
    vacant(origin,sec,t);
    vacant(segment,t,t+a.moveS);
    at = next;
    sec = t+a.moveS;
end
need(retired || isequal(at,a.dock),'express return');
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
            edge = finish;
            if isfield(map,'endRobot')
                edge = min(finish,map.endRobot(r));
                if first>=map.endRobot(r)
                    continue
                end
            end
            p = robots{r}(first+1:edge+1,:);
            need(~any(ismember(p,grid,'rows')),'express collision');
        end
    end
end

function need(ok,why)
if ~ok
    error('rap:TrafficAudit','Invalid traffic evidence: %s.',why);
end
end
