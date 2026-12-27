function issues = auditSupply(m,in,events,decks,tracks,journal,log,inputs)
%AUDITSUPPLY Replay recorded offers without calling the online planner.
issues = strings(0,1);
try
    replay(m,in,events,decks,tracks,journal,log,inputs);
catch ex
    issues(end+1,1) = string(ex.message);
    if ~strcmp(ex.identifier,'rap:SupplyAudit') && ~isempty(ex.stack)
        issues(end+1,1) = string(ex.stack(1).name)+" at "+ex.stack(1).line;
    end
end
end

function replay(m,in,events,decks,tracks,journal,log,inputs)
groups = [in.order];
boxes = [groups.boxes];
ids = [boxes.boxId];
need(numel(inputs)==numel(log),'missing decision receipt');
times = [events.timeS];
placed = [events.kind]=="Place";
belongs = [events.palletId];
labels = [events.boxId];
pallets = unique(string({decks.palletId}),'stable');
names = string({decks.palletId});
why = string({decks.why});
markers = zeros(m.armCount,3);
seen = 0;
changed = zeros(1,0);
need(isequal(unique(journal.epochs(:,1)).',unique(times(times>=journal.begin))),'decision ticks');
for tick = journal.epochs.'
    t = tick(1);
    cursor = tick(2);
    for lane = 1:m.armCount
        p = tick(2+lane);
        if ~p
            markers(lane,:) = 0;
            continue
        end
        key = pallets(p);
        past = times<=t & placed & belongs==key;
        n = nnz(past);
        changes = names(1:cursor)==key;
        version = nnz(changes & why(1:cursor)=="removed");
        if isequal(markers(lane,:),[p n version])
            continue
        end
        markers(lane,:) = [p n version];
        locked = tick(2+m.armCount+lane);
        first = n+1+(locked~=0);
        pos = find(changes,1,'last');
        before = decks(pos).boxes;
        if first>numel(before)
            continue
        end
        seen = seen+1;
        need(seen<=numel(log),'omitted window');
        a = log(seen);
        s = inputs{seen};
        need(a.timeS==t && a.lane==lane && a.palletId==key && s.now==t && s.lane==lane && ...
            s.first==first && s.revision==cursor,'trigger or locked prefix');
        if locked
            need(ids(locked)==before(first-1).boxId,'in-flight scan');
        end
        range = first:min(first+m.window-1,numel(before));
        win = [before(range).boxId];
        need(isequal(win,a.window) && isequal(ids(s.window),win),'wrong window');
        [ok,ix] = ismember([before.boxId],ids);
        need(all(ok),'unknown member');
        dims = [[boxes(ix).lengthMm].' [boxes(ix).widthMm].' [boxes(ix).heightMm].'];
        turn = [before.rotationDeg]==90;
        dims(turn,1:2) = dims(turn,[2 1]);
        shapes = [vertcat(before.xyzMm) dims];
        need(isequal(shapes,s.poses),'changed forecast geometry');
        for r = 1:numel(tracks)
            need(isequal(tracks{r}(t+1,:),s.locations(r,:)),'prediction changed position');
        end
        need(a.rounds>=0 && a.rounds<=3 && a.asked==size(a.offers,1),'round limit');
        need(isfinite(a.seconds) && a.seconds>=0,'computation time');
        checkFacts(m,s,events,ids,labels,times);
        validateOffers(m,s,a,shapes(range,:));
        order = a.chosen;
        if ~isequal(order,1:numel(win))
            cursor = cursor+1;
            changed(end+1) = cursor;
            expected = before;
            expected(range) = before(range(order));
            need(cursor<=numel(decks) && why(cursor)=="supply" && decks(cursor).palletId==key && ...
                decks(cursor).timeS==t && decks(cursor).stacked==n && ...
                isequal(expected,decks(cursor).boxes),'supply order or pose');
        end
    end
end
need(seen==numel(log) && isequal(reshape(find(why=="supply"),1,[]),changed),'extra supply revision');
% Check every full or revised plan one physical insertion at a time. A
% placed parcel must be the head after the latest prior revision.
for k = 1:numel(decks)
    row = decks(k);
    if ~isempty(row.boxes) && (row.why=="supply" || row.why=="plan")
        rap.auditDeckGeometry(row.boxes,boxes,ids,boxes(find(ids==row.boxes(1).boxId,1)).orderId);
    end
end
for e = events(placed)
    ix = find(names==e.palletId & [decks.timeS]<e.timeS,1,'last');
    ordinal = nnz(placed & belongs==e.palletId & times<=e.timeS);
    need(~isempty(ix) && ordinal<=numel(decks(ix).boxes) && ...
        decks(ix).boxes(ordinal).boxId==e.boxId,'placement sequence');
end
end

function checkFacts(m,s,events,ids,labels,times)
% Verify one-way inputs from recorded custody, including retrieval status.
t = s.now;
for k = 1:numel(s.window)
    code = s.window(k);
    slot = find(labels==ids(code) & times<=t,1,'last');
    place = s.source(k);
    if ~isempty(slot)
        need(events(slot).place==place,'observed location');
    end
    if startsWith(place,"F")
        expected = [0 0 0];
    else
        dest = m.lanes(m.feeds(s.lane,1),:);
        extra = m.time.pickS+m.time.dropS;
        rack = 0;
        if startsWith(place,"R") && place~="RET"
            pos = s.locations(str2double(extractAfter(place,1)),:);
            extra = m.time.dropS;
        elseif startsWith(place,"K")
            id = str2double(extractBetween(place,2,2));
            pos = m.dispatch(id,:);
            if place~=m.rackOut(id)
                rack = id;
                live = s.jobs(1:numel(s.window),:);
                fetching = live(:,5)==id & live(:,4)==0 & ...
                    reshape(s.source(1:numel(s.window))~=m.rackOut(id),[],1);
                if any(fetching)
                    extra = extra+m.time.rackS;
                    if fetching(k)
                        rack = 0;
                    end
                end
            end
        elseif ismember(place,m.belts)
            pos = m.inbound(m.belts==place,:);
        else
            % Before admission all unarrived members must be screened.
            need(false,'unreleased member');
        end
        distance = m.travel(pos,dest)*m.time.cellS;
        expected = [distance+extra distance rack];
    end
    need(isequal(expected,s.local(k,:)),'local arrival evidence');
end
end

function validateOffers(m,s,a,dims)
n = numel(a.window);
range = 1:n;
valid = sortrows(perms(range));
for j = 1:n
    for i = 1:j-1
        if dims(i,3)>=dims(j,3)
            continue
        end
        hi = min(dims(i,1:2)+dims(i,4:5),dims(j,1:2)+dims(j,4:5));
        if all(hi>max(dims(i,1:2),dims(j,1:2)))
            [~,at] = sort(valid,2);
            valid(at(:,j)<at(:,i),:) = [];
        end
    end
end
need(ismember(a.chosen,valid,'rows'),'precedence');
service = m.time.placeS+m.time.scanS;
count = size(valid,1);
% Reconstruct rack ranks by counting all earlier occurrences in each group.
base = repmat(s.local(:,1).',count,1);
[~,positions] = sort(valid,2);
for i = range
    group = s.local(i,3);
    if group>0
        number = sum(positions(:,s.local(:,3)==group)<=positions(:,i),2);
        base(:,i) = base(:,i)+number*m.time.rackS;
    end
end
ready = s.now+base(sub2ind([count n],repmat((1:count).',1,n),valid));
finish = max([s.start+n*service+zeros(count,1) ready+(n:-1:1)*service],[],2);
score = 10*finish+sum(s.local(:,2));
if m.supply=="oneway"
    [v,best] = min(score);
    need(a.asked==0 && a.rounds==0 && a.originalJ==score(1) && ...
        a.chosenJ==v && isequal(a.chosen,valid(best,:)),'local rack timing or cost');
    return
end
codes = valid*10.^(n-1:-1:0).';
need(any(a.offers(:,2)==codes(1)),'original missing');
scores = Inf(count,1);
answer = zeros(count,n);
rounds = 0;
asked = 0;
bound = Inf;
for round = 1:3
    [~,by] = sort(score);
    query = unique([by(1:min(8,count));1],'stable');
    query = query(~isfinite(scores(query)));
    if isempty(query)
        break
    end
    rounds = round;
    for k = query.'
        asked = asked+1;
        need(asked<=a.asked && isequal(a.offers(asked,1:2),[round codes(k)]),'shortlist or duplicate');
        [eta,drive] = checkDelivery(m,s,valid(k,:));
        cost = 10*max([s.start+n*service eta(valid(k,:))+(n:-1:1)*service])+drive;
        need(isequal([cost drive eta],a.offers(asked,3:end)),'predicted service or drive');
        scores(k) = cost;
        answer(k,:) = eta;
    end
    [v,best] = min(scores);
    if v>=bound
        break
    end
    bound = v;
    next = answer(best,:);
    score = max([s.start+n*service+zeros(count,1) ...
        reshape(next(valid),count,n)+(n:-1:1)*service],[],2);
end
need(rounds==a.rounds && asked==a.asked && scores(1)==a.originalJ && ...
    v==a.chosenJ && isequal(a.chosen,valid(best,:)) && v<=a.originalJ,'winner or stop');
end

function [arrival,drive] = checkDelivery(m,s,order)
% Rebuild each belt as a list of exit times. The oldest outstanding
% pickup releases the next slot. Resolve every tie by ascending robot ID.
fleet = s.fleet;
racks = s.racks;
lines = repmat({[]},1,numel(racks));
eta = zeros(1,size(s.jobs,1));
drive = s.booked;
for i = unique([s.ahead order],'stable')
    a = s.jobs(i,:);
    t = a(3);
    if a(4)
        q = lines{a(4)};
        if numel(q)>=m.beltCount
            t = max(t,q(end-m.beltCount+1));
        end
        t = max(t,racks(a(4)))+m.time.rackS;
        racks(a(4)) = t;
    end
    if a(5) && ~isempty(lines{a(5)})
        t = max(t,lines{a(5)}(end));
    end
    pick = a(7);
    if a(6)<0
        best = Inf;
        for r = 1:size(fleet,1)
            route = m.travel(m.cells(fleet(r,2),:),m.cells(a(1),:))*m.time.cellS;
            at = max(fleet(r,1),t)+route;
            if at<best
                best = at;
                which = r;
                empty = route;
            end
        end
        pick = best+m.time.pickS;
        loaded = m.travel(m.cells(a(1),:),m.cells(a(2),:))*m.time.cellS;
        drive = drive+empty+loaded;
        eta(i) = pick+loaded+m.time.dropS;
        fleet(which,:) = [eta(i) a(2)];
    else
        eta(i) = a(6);
    end
    if a(5)
        lines{a(5)}(end+1) = max(t,pick);
    end
end
arrival = eta(1:numel(order));
end

function need(valid,why)
if ~valid
    error('rap:SupplyAudit','Invalid supply evidence: %s.',why);
end
end
