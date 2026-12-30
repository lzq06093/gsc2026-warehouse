function E = repairPanel(t,plan)
%REPAIRPANEL Compare automatic time pairs and the unconditional transport floor.
%   Inputs - Verified order-level E4 table and locked analysis plan.
%   Outputs - Four-policy bars, primary and reference pairs, and all six classes plus total.
%   Units - Seconds or moves. Never convert the transport floor to time.
%   Errors - rap:FigureInput for invalid counts, stopped trials or missing observations.
E.names = ["rebuild" "rebuildFree" "restore" "local" "rebuildAmple"];
E.conditions = ["lower" "middle" "upper" "pair" "triple" "batch" "all"];
E.comparators = ["rebuildFree" "fullRebuildBound" "rebuildAmple" "rebuild"];
E.ids = ["E4" "E4Moves" "E4Ample" "E4TwoTables"];
groups = [2 0 5 1];
slots = height(t);
amount = zeros(6*slots,5);
elapsed = amount;
handoff = amount;
stopped = strings(size(amount));
level = zeros(6*slots,1);
moves = zeros(6*slots,2);
totals = zeros(slots,7);
expected = [1 1 1 2 3];
for j = 1:6
    key = E.conditions(j)+"_";
    names = [E.names "n" "r" "bound" "charged" "difference" E.names+"_stage" E.names+"_reason"];
    absent = t.(key+"request")=="unavailable";
    for field = names
        insist(isequal(t.(key+field)=="unavailable",absent),"Inconsistent E4 availability.");
    end
    for i = reshape(find(~absent),1,[])
        pos = (j-1)*slots+i;
        level(pos) = j;
        n = scalar(t.(key+"n")(i));
        r = scalar(t.(key+"r")(i));
        req = str2double(split(t.(key+"request")(i),"/"));
        ids = req(2:end);
        insist(req(1)>=1 && fix(req(1))==req(1) && req(1)<=scalar(t.pallets(i)) && ...
            numel(ids)==r && numel(unique(ids))==r && all(ismember(ids,1:n)) && ...
            ((j==6 && r>=2) || (j<6 && r==expected(j))),"Invalid E4 request.");
        for m = 1:5
            name = key+E.names(m);
            v = str2double(split(t.(name)(i),"/"));
            insist(numel(v)==6 && all(isfinite(v)) && all(v(1:3)>=0) && ...
                ismember(v(4),[0 1]) && fix(v(1))==v(1),"Invalid repair measures.");
            phase = t.(name+"_stage")(i);
            why = t.(name+"_reason")(i);
            if v(4)==1
                insist(ismember(phase,["unload" "refill" "exchange" "close" "local"]) && ...
                    ismember(why,["heavy" "pick" "approach" "reach" "covered" "place" "carry" ...
                    "buffer" "gate" "access" "arrange" "attempts" "home"]),"Missing handoff cause.");
                stopped(pos,m) = phase+"/"+why;
            else
                insist(phase=="none" && why=="none","Refusal on automatic case.");
            end
            amount(pos,m) = v(1);
            elapsed(pos,m) = v(2);
            handoff(pos,m) = v(4);
        end
        count = rap.repairBound(n,r,amount(pos,4),handoff(pos,4));
        insist(count.bound==scalar(t.(key+"bound")(i)) && count.charged==scalar(t.(key+"charged")(i)) ...
            && count.difference==scalar(t.(key+"difference")(i)),"E4 bound or handoff charge.");
        if handoff(pos,2)
            insist(all(handoff(pos,[1 5])==1),"Free lost a completed pair.");
        else
            insist(amount(pos,2)==count.bound,"Wrong full rebuild count.");
        end
        moves(pos,:) = [count.charged count.bound];
        totals(i,:) = totals(i,:)+[1 ~any(handoff(pos,[2 4])) handoff(pos,:)];
    end
end
fields = ["available" "localFreePairs" E.names+"Handoffs"];
for k = 1:numel(fields)
    insist(isequal(totals(:,k),str2double(t.(fields(k)))),"Wrong E4 per-order totals.");
end
E.labels = "none";
E.bars = zeros(12,15);
E.summary = zeros(28,15);
for j = 1:7
    use = level==j;
    if j==7
        use = level~=0;
    end
    failures = sum(handoff(use,:),1);
    tags = ones(1,5);
    for m = 1:5
        label = counted(stopped(use,m));
        if ~ismember(label,E.labels)
            E.labels(end+1) = label;
        end
        tags(m) = find(E.labels==label);
    end
    if j<=3
        common = use & ~any(handoff(:,1:4),2);
        insist(any(common),"No common automatic time observations.");
        for m = 1:4
            paired = use & ~any(handoff(:,[4 m]),2);
            E.bars(4*j-4+m,:) = [j m slots nnz(use) failures(m) nnz(common) ...
                mean(amount(common,m)) mean(elapsed(common,m)) sum(amount(use,m)) sum(elapsed(use,m)) ...
                nnz(paired) failures(4) mean(elapsed(paired,4)-elapsed(paired,m)) tags(m) tags(4)];
        end
    end
    for h = 1:4
        m = groups(h);
        if m==0
            values = moves(use,:);
            staff = 0;
            token = 1;
            unit = 2;
        else
            paired = use & ~any(handoff(:,[4 m]),2);
            values = elapsed(paired,[4 m]);
            staff = failures(m);
            token = tags(m);
            unit = 1;
        end
        insist(~isempty(values),"No E4 observations for this contrast.");
        d = values(:,1)-values(:,2);
        scope = 3;
        if j==1
            if h<=2
                scope = 1;
                spec = plan.primary.(E.ids(h));
                confidence = spec.confidence;
            else
                scope = 2;
                spec = plan.reference.(E.ids(h));
                confidence = plan.confidence;
            end
            insist(string(spec.second)==E.comparators(h),"Wrong E4 comparison order.");
            E.pairs.(E.ids(h)) = rap.pairedSummary(values(:,1),values(:,2),spec.seed,confidence);
        end
        E.summary(4*j-4+h,:) = [j scope h unit nnz(use) numel(d) failures(4) staff tags(4) token ...
            mean(d) median(d) nnz(d<0) nnz(d==0) nnz(d>0)];
    end
end
end

function name = counted(stops)
stops(stops=="") = [];
codes = unique(stops);
name = "none";
if ~isempty(codes)
    parts = strings(numel(codes),1);
    for k = 1:numel(codes)
        parts(k) = codes(k)+"="+nnz(stops==codes(k));
    end
    name = join(parts," + ");
end
end

function x = scalar(text)
x = str2double(text);
insist(isscalar(x) && isfinite(x) && x==fix(x),"Invalid E4 count.");
end

function insist(ok,reason)
if ~ok
    error('rap:FigureInput','%s',reason);
end
end
