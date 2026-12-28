function [ok,out,back] = gate4Diversion(d,e)
%GATE4DIVERSION A screen record needs exactly one complete automatic receipt.
out = false(size(d.ids));
back = out;
ok = false;
marked = d.rejected~="";
has = isfield(d,'side') && ~isempty(d.side.sentAsItem);
if ~ismember(d.plan.series,["practice" "repeat"])
    ok = ~has && ~any(marked);
    return
end
arrived = e(e(:,3)=="BoxArrival" & e(:,8)=="HOLD",:);
if ~any(marked)
    ok = ~has && isempty(arrived);
    return
end
offset = nnz(startsWith(d.script,"side|"));
n = nnz(marked);
if ~has || numel(unique(arrived(:,5)))~=n || size(arrived,1)~=n || ...
        ~isequal(d.side.sentAsItem(:),arrived(:,5)) || ...
        ~isequal(sort(d.ids(marked).'),sort(arrived(:,5))) || size(d.side.items,1)~=offset+n
    return
end
m = rap.oversizeMap();
a = d.side.log;
if isempty(a) || size(a,2)~=5 || ~issorted(a(:,1)) || a(end,1)~=d.side.endS || ...
        any(a(:,3)<0 | a(:,3)>offset+n | fix(a(:,3))~=a(:,3)) || ...
        any(a(:,2)<1 | a(:,2)>numel(m.events) | fix(a(:,2))~=a(:,2))
    return
end
% Preserve the ordinary ledger. Only publish dispositions after the entire join passes.
delivered = out;
returned = back;
for k = 1:n
    b = arrived(k,5);
    i = find(d.ids==b,1);
    time = d.arrivals(i);
    if ~ismember(d.rejected(i),["size" "weight" "bigArm"]) || d.rejected(i)~=arrived(k,9) || ...
            str2double(arrived(k,2))~=time || d.where(i)~="HOLD" || ...
            ismember(d.states(i),["Returned" "Stored" "Shipped"]) || ...
            any(e(:,5)==b & ~ismember(e(:,3),["BoxArrival" "RecallRequest"]))
        return
    end
    idx = offset+k;
    row = d.side.items(idx,:);
    t = a(a(:,3)==idx,:);
    ev = m.events(t(:,2));
    if row(6)~=0 || row(2)<time || row(3)~=row(2)-time || row(5)>d.side.endS || ...
            any(ismember(ev,["Late" "Reject"])) || ~any(ev=="Pick") || ...
            ~isequal(t(ev=="Arrival",[1 4 5]),[time 0 0]) || ...
            ~isequal(t(ev=="Admit",[1 4 5]),[row(2) 0 m.in])
        return
    end
    request = d.requests(string({d.requests.boxId})==b);
    drops = t(ev=="Drop",:);
    if isempty(request)
        if row(1)~=m.sent || any(ev=="Request") || nnz(ev=="Book")~=1 || ...
                ~any(drops(:,5)==m.out & drops(:,1)<row(4)) || row(4)<=row(2) || row(4)>row(5) || ...
                ~isequal(t(ev=="Load",[1 4 5]),[row(4) m.out m.truck]) || ...
                ~isequal(t(ev=="Depart",[1 4 5]),[row(5) m.truck m.sent])
            return
        end
        delivered(i) = true;
    else
        if row(1)~=m.ret || row(4)~=-1 || row(5)<request(1).timeS || any(ismember(ev,["Load" "Depart"])) || ...
                ~isequal(t(ev=="Request",1),[request.timeS].') || ...
                ~isequal(drops(drops(:,5)==m.ret,[1 4 5]),[row(5) m.cart m.ret])
            return
        end
        returned(i) = true;
    end
end
out = delivered;
back = returned;
ok = true;
end
