function ok = gate4Help(d,e,diverted)
%GATE4HELP Parse the input incidents and independently count manual transfers.
% Arm and carrier alarms use their ordinary v41 ownership rules. The frozen
% long outbound interruption is specifically a placement, never extraction.
m = rap.warehouseMap("islands");
alarmS = 600;
units = ["R" "U" "K" "A" "E"];
reasons = ["robot" "intake" "rack" "outbound" "cart"];
expected = strings(1,0);
for row = d.script(startsWith(d.script,"fail|"))
    parts = split(row,"|");
    len = str2double(parts(4));
    if len<0 || len>alarmS
        kind = reasons(units==extractBefore(parts(2),2));
        expected(end+1) = join([string(str2double(parts(3))+alarmS) parts(2) kind],"|");
    end
end
alarms = e(e(:,3)=="Rescue",:);
observed = strings(1,0);
for k = 1:size(alarms,1)
    observed(end+1) = join(alarms(k,[2 4 9]),"|");
end
ok = isequal(sort(expected(:)),sort(observed(:)));
manual = d.ids(d.where=="HOLD" & ~diverted);
ok = ok && ~any(d.rejected~="" & ~diverted) && numel(manual)==sum([d.report.orders.withHuman]);
if ~isfield(d.report,'faults')
    ok = ok && isempty(expected) && isempty(manual) && ~any(ismember(e(:,3),["ManualRack" "ManualStore"]));
    return
end
f = d.report.faults;
for k = 1:numel(reasons)
    ok = ok && nnz(alarms(:,9)==reasons(k))==f.calls.(reasons(k));
end
list = strings(1,0);
held = strings(1,0);
for j = find(ismember(e(:,3),["ManualRack" "ManualStore"])).'
    list(end+1) = join([e(j,2) extractAfter(e(j,4),1) e(j,5) e(j,8)],"|");
end
for j = find(e(:,3)=="Rescue").'
    stamp = e(j,2);
    who = e(j,4);
    prefix = stamp+"|"+who+"|";
    if e(j,9)=="robot"
        previous = string(str2double(stamp)-alarmS)+"|"+who+"|";
        for item = f.restart(startsWith(f.restart,previous))
            fields = split(item,"|");
            key = fields(3);
            if ~any(startsWith(f.reassignments,previous+key+"|"))
                list(end+1) = prefix+key+"|HOLD";
                held(end+1) = key;
            end
        end
    elseif e(j,9)=="intake"
        prior = e(1:j-1,:);
        from = str2double(extractAfter(who,1));
        other = m.names(find((1:numel(m.belts))~=from,1));
        candidates = prior(prior(:,3)=="BoxArrival" & prior(:,8)==m.names(from),5);
        handled = prior(ismember(prior(:,3),["Unload" "Collect"]),5);
        eligible = setdiff(candidates,[handled;d.report.heavyZone.boxes(:)]);
        for key = reshape(eligible,1,[])
            list(end+1) = prefix+key+"|"+other;
        end
    end
end
ok = ok && f.manualMoves==numel(list) && isequal(sort(list(:)),sort(f.handling(:))) && ...
    isequal(sort(held(:)),sort(f.held(:))) && isequal(sort(manual(:)),sort(held(:)));
end
