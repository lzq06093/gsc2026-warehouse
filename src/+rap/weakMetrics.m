function q = weakMetrics(d,problem)
%WEAKMETRICS Classify audit reports and logged transfers without dispatch.
q = struct('rank',0,'test',"",'place',"",'atS',Inf,'finishS',-1,'quietS',0,'startS',0, ...
    'held',0,'allowed',0,'endPlace',"warehouse",'waitPlace',"floor");
if problem~=""
    if problem=="rap:WarehouseStalled"
        q = set(q,3,"horizon","floor");
    else
        q = set(q,4,"runtime-"+problem,"warehouse");
    end
    return
end
c = d.checks;
p = d.progress;
q.finishS = d.report.endS;
if isfield(d,'side') && d.side.endS>q.finishS
    q.finishS = d.side.endS;
    q.endPlace = "oversize";
end
q.atS = q.finishS;
q.startS = p.startS;
q.quietS = p.quietS;
if any(~endsWith(p.belts,"|"))
    q.waitPlace = "belt";
end
sent = d.states=="Shipped";
returned = d.states=="Returned" & (d.where=="RET" | (startsWith(d.where,"Q") & ismember(d.ids,d.problemIds)));
staff = d.where=="HOLD" & d.rejected=="";
screen = d.where=="HOLD" & d.rejected~="";
kept = false(size(sent));
if isfield(d.report,'changes')
    kept = d.states=="Stored" & ismember(d.ids,d.report.changes.kept);
end
q.held = nnz(staff);
q.allowed = mandated(d,staff);
if c.lost || numel(d.ids)~=sum([d.report.orders.boxes])
    q = set(q,4,"loss","ledger");
elseif c.duplicate || numel(unique(d.ids))~=numel(d.ids)
    q = set(q,4,"duplicate","ledger");
elseif c.collisions
    q = set(q,4,"collision","arm");
elseif any(ismember(d.ids(sent),string({d.requests.boxId})))
    q = set(q,4,"recalledShipment","truck");
elseif isfield(d.report,'changes') && any(ismember(d.ids(sent),[d.report.changes.kept d.report.changes.dropped]))
    q = set(q,4,"withdrawnShipment","truck");
elseif ~isempty(c.traffic)
    q = set(q,4,"trafficAudit","floor");
elseif ~isempty(c.island)
    q = set(q,4,"islandAudit","transfer");
elseif ~isempty(c.issues)
    q = set(q,4,"inventoryAudit","ledger");
elseif c.unstable || c.mismatches || c.replayed~=numel(d.calls) || ...
        any(cellfun(@(x) ~isempty(x.issues) || ~x.same,d.calls))
    q = set(q,4,"armAudit","arm");
elseif numel(d.requests)~=size(d.choices,1)
    q = set(q,4,"requestCount","ledger");
elseif c.events~=numel(d.events) || c.events~=d.report.events || d.report.jobs~=numel(d.jobs)
    q = set(q,4,"eventCount","ledger");
elseif ~any(p.flags) && any(sent+returned+kept+staff+screen~=1)
    q = set(q,4,"terminalCustody","ledger");
elseif any(p.flags)
    names = ["pending" "horizon" "quiet3600" "moving3600"];
    k = find(p.flags,1);
    location = "floor";
    if k==3
        location = q.waitPlace;
        q.atS = p.startS+3600;
    end
    q = set(q,3,names(k),location);
elseif q.held>q.allowed
    q = set(q,2,"excessHandoff","staff");
end
end

function count = mandated(d,staff)
% A removal requires both a terminal parcel and its alarm, label or handover.
allowed = false(size(staff));
if ~any(staff)
    count = 0;
    return
end
e = split(d.events(:),"|",2);
if isfield(d.report,'faults')
    f = d.report.faults;
    for row = reshape(f.handling,1,[])
        v = split(row,"|");
        if v(4)=="HOLD" && any(e(:,3)=="Rescue" & e(:,4)==v(2) & e(:,2)==v(1)) && ...
                ismember(v(3),f.held)
            allowed(d.ids==v(3)) = true;
        end
    end
end
for n = reshape(find(e(:,9)=="handedToHuman"),1,[])
    pid = e(n,6);
    group = e(:,6)==pid;
    if e(n,3)=="Convey" && e(n,4)=="E1"
        keys = e(group & e(:,3)=="Collect",5);
        if any(ismember(keys,string({d.labels.boxId})))
            allowed(ismember(d.ids,keys)) = true;
        end
    elseif e(n,3)=="Recall"
        for c = d.calls
            if c{1}.palletId==pid && c{1}.outcome=="handedToHuman"
                allowed(ismember(d.ids,c{1}.members)) = true;
            end
        end
    end
end
count = nnz(allowed & staff);
end

function q = set(q,v,name,place)
q.rank = v;
q.test = name;
q.place = place;
end
