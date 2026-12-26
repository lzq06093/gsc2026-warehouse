function windows = flowDwell(W,knownS)
%FLOWDWELL Reconstruct continuous intervals from events and deck changes.
% Columns are input ordinal, location category, inclusive start, exclusive end.
% Categories in order: expected, inbound, slot, robot, feed, open deck, sealed.
n = numel(W.ids);
category = ones(1,n);
since = zeros(1,n);
member = strings(1,n);
windows = zeros(0,4);
m = W.map;
[~,idx] = ismember([W.log.boxId],W.ids);
slots = [m.slots.slotId];
rev = W.deckLog;
cursor = 1;
for k = 1:numel(W.log)
    e = W.log(k);
    i = idx(k);
    t = e.timeS;
    if e.type=="BoxArrival"
        setPlace(i,2*(e.outcome=="accepted"),t);
    elseif e.kind=="Pick"
        setPlace(i,4,t);
    elseif e.kind=="Drop"
        setPlace(i,5*any(m.feedList==e.place),t);
    elseif e.kind=="Shelve"
        assert(any(slots==e.place));
        setPlace(i,3,t);
    elseif e.kind=="Retrieve"
        setPlace(i,0,t);
    elseif e.kind=="Scan" && category(i)==5
        setPlace(i,0,t-m.time.scanS);
    elseif e.kind=="Place"
        member(i) = e.palletId;
        setPlace(i,6,t);
    elseif e.kind=="Return"
        member(i) = "";
        setPlace(i,0,t);
    elseif e.kind=="Fetch"
        setPlace(find(member==e.palletId),6,t);
    elseif e.kind=="Load" || (e.kind=="Recall" && e.outcome=="handedToHuman")
        group = member==e.palletId;
        setPlace(find(group),0,t);
        member(group) = "";
    end
    if e.outcome=="closed"
        setPlace(find(member==e.palletId),7,t);
    end
    if k<numel(W.log) && W.log(k+1).timeS==t
        continue
    end
    while cursor<=numel(rev) && rev(cursor).timeS<=t
        edit = rev(cursor);
        if edit.why=="extra" || edit.why=="closed"
            group = find(ismember(W.ids,[edit.boxes.boxId]));
            member(group) = edit.palletId;
            setPlace(group,7,edit.timeS);
        end
        cursor = cursor+1;
    end
end
setPlace(1:n,0,W.timeS);
windows = sortrows(windows,[1 3 4 2]);

    function setPlace(items,value,clock)
        for j = reshape(items,1,[])
            if category(j)==value
                continue
            end
            a = max(knownS,since(j));
            if category(j)>0 && clock-a>=4
                windows(end+1,:) = [j category(j) a clock];
            end
            category(j) = value;
            since(j) = clock;
        end
    end
end
