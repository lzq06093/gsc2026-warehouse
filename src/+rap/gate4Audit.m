function [pass,editOnly,why] = gate4Audit(d,matched)
%GATE4AUDIT Use only supplied incident records, completed history and receipts.
m = rap.warehouseMap("islands");
e = split(d.events(:),"|");
r = d.report;
c = d.checks;
ledger = rap.faultCondition(d,matched);
finish = c.queueEmpty && ~any(d.progress.flags) && r.endS<=m.time.limitS && ...
    all(ismember(string({r.orders.state}),["Shipped" "Cancelled" "Empty"])) && ...
    c.events==numel(d.events) && r.events==c.events && r.jobs==numel(d.jobs);
[custody,out,back] = rap.gate4Diversion(d,e);
diverted = out | back;
safe = all(ledger(2:3)) && c.lost==0 && c.duplicate==0 && numel(d.ids)==numel(d.states) && ...
    numel(d.ids)==numel(d.where) && custody;
witness = d.script(startsWith(d.script,"witness|"));
if ~isempty(witness)
    parts = split(witness(1),"|");
    if numel(parts)==8
        at = str2double(parts(2));
        a = str2double(parts(5));
        z = str2double(parts(6));
        job = e(:,4)==parts(3) & e(:,5)==parts(4) & e(:,2)==parts(5);
        if startsWith(parts(3),"R")
            hit = any(job & e(:,3)=="Pick");
        else
            hit = any(job & e(:,3)=="Scan" & e(:,9)=="stack");
        end
        safe = safe && hit && z-a>=4 && at==floor((a+z)/2) && ...
            any(e(:,3)=="RobotFailure" & e(:,4)==parts(3) & e(:,2)==parts(2));
    else
        when = str2double(e(ismember(e(:,3),["RobotFailure" "RecallRequest"]) | ...
            (e(:,3)=="Scan" & e(:,9)=="unreadable"),2));
        safe = safe && numel(when)==7 && rangeOf(when)<=m.time.openS;
    end
end
requests = d.script(startsWith(d.script,"ask|"));
valid = numel(requests)==numel(d.requests) && numel(requests)==size(d.choices,1);
early = false(size(d.ids));
sent = d.states=="Shipped" | out;
staff = d.where=="HOLD" & ~diverted;
for j = 1:min([numel(requests) numel(d.requests) size(d.choices,1)])
    q = d.requests(j);
    i = d.choices(j,3);
    valid = valid && requests(j)=="ask|"+q.boxId+"|"+string(q.timeS) && q.boxId==d.ids(i) && ...
        q.timeS==d.choices(j,6) && isfinite(q.endedS) && q.endedS>=q.timeS;
    if diverted(i)
        early(i) = true;
        valid = valid && back(i) && ~sent(i) && ~ismember(q.stage,["loaded" "shipped"]);
    elseif ismember(q.stage,["loaded" "shipped"])
        valid = valid && sent(i) && any(e(:,3)=="Load" & e(:,6)==d.where(i) & str2double(e(:,2))<=q.timeS);
    else
        early(i) = true;
        valid = valid && ~sent(i) && ((q.state=="Completed" && d.states(i)=="Returned" && ...
            (d.where(i)=="RET" || ismember(q.boxId,d.problemIds))) || (q.state=="HandedToHuman" && staff(i)));
    end
end
help = rap.gate4Help(d,e,diverted);
edited = false(size(sent));
verified = true;
if isfield(r,'changes')
    fields = split(r.changes.records(:),"|");
    accepted = ismember(fields(:,3),["drop" "cancel"]) & ismember(fields(:,5),["kept" "returned"]);
    targets = unique(fields(accepted,4));
    ids = unique([r.changes.kept r.changes.dropped]);
    verified = isequal(targets(:),ids(:));
    edited = ismember(d.ids,ids);
end
wanted = ~(early | staff | edited);
editOnly = isequal(wanted,sent);
[ok,reductions] = labelReceipts(d,e,m);
shipped = verified && ok && isequal(wanted & ~reductions,sent) && sideReceipts(d,nnz(diverted));
if ismember(d.plan.series,["practice" "repeat"])
    shipped = shipped && custody;
end
pass = [finish safe valid help shipped matched];
labels = ["completion" "inventory or safety" "recall" "staff custody" "shipment" "independent history"];
why = labels(~pass);
end

function amount = rangeOf(v)
amount = max(v)-min(v);
end

function [ok,removed] = labelReceipts(d,e,m)
ok = false;
removed = false(size(d.ids));
for label = d.labels
    b = label.boxId;
    scan = e(e(:,3)=="Scan" & e(:,5)==b,:);
    put = e(e(:,3)=="Sort" & e(:,5)==b & startsWith(e(:,8),"Q"),:);
    if label.problem~="unreadable" || size(scan,1)~=m.time.scanTries || ...
            ~all(scan(1:end-1,9)=="again") || scan(end,9)~=label.problem || ...
            size(put,1)~=1 || str2double(put(1,2))<=str2double(scan(end,2)) || ...
            any(e(:,5)==b & ismember(e(:,3),["Collect" "Place"]))
        return
    end
    prefix = scan(end,2)+"|"+scan(end,6)+"|removed|";
    revision = d.decks(startsWith(d.decks,prefix));
    i = find(d.ids==b,1);
    if isempty(revision) || ~any(~contains(revision,"|"+b+",")) || isempty(i) || ...
            d.states(i)~="Returned" || d.where(i)~=put(1,8) || ~ismember(b,d.problemIds)
        return
    end
    removed(i) = true;
end
ok = nnz(removed)==numel(d.labels);
end

function ok = sideReceipts(d,n)
items = d.script(startsWith(d.script,"side|"));
if isempty(items)
    ok = n>0 || ~isfield(d,'side');
    return
end
map = rap.oversizeMap();
ok = isfield(d,'side') && numel(d.side.sentAsItem)==n && size(d.side.items,1)==numel(items)+n;
if ok
    expected = repmat(map.sent,numel(items),1);
    fields = split(items(:),"|");
    expected(str2double(fields(:,4))>0) = map.ret;
    ok = isequal(d.side.items(1:numel(items),1),expected) && ~any(d.side.items(:,6));
end
end
