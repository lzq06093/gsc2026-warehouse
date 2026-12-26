function d = flowEvidence(W,in,plan,opts,choices,checks,calls)
%FLOWEVIDENCE Rank-only schedules and complete identity-preserving histories.
d.plan = plan;
d.choices = choices;
d.stops = opts.stops;
d.labels = opts.labels;
d.arrivals = [in.arrivalS];
d.events = strings(1,numel(W.log));
for j = 1:numel(W.log)
    e = W.log(j);
    kind = e.kind;
    if kind==""
        kind = e.type;
    end
    outcome = e.outcome;
    if outcome=="done"
        outcome = "";
    end
    d.events(j) = join([string(str2double(extractAfter(e.eventId,3))) string(e.timeS) kind ...
        e.robotId e.boxId e.palletId e.orderId e.place outcome],"|");
end
d.jobs = strings(1,numel(W.jobs));
for j = 1:numel(W.jobs)
    a = W.jobs(j);
    d.jobs(j) = join([a.kind string(a.robot) a.boxId string([a.fromCell a.toCell ...
        a.assignedS a.pickedS a.droppedS]) a.fromPlace a.toPlace],"|");
end
d.decks = strings(1,numel(W.deckLog));
for j = 1:numel(W.deckLog)
    a = W.deckLog(j);
    row = [string(a.timeS) a.palletId a.why string(a.stacked)];
    for b = a.boxes
        row(end+1) = join([b.boxId string([b.xyzMm b.rotationDeg])],",");
    end
    d.decks(j) = join(row,"|");
end
d.tracks = strings(1,numel(W.paths));
for j = 1:numel(W.paths)
    xy = diff(W.paths{j},1,1);
    symbols = 'SW.EN';
    seq = symbols(3+xy(:,1)+2*xy(:,2));
    first = [1 find(diff(double(seq))~=0)+1];
    d.tracks(j) = join(string(diff([first numel(seq)+1]))+string(cellstr(seq(first).')).',"");
end
d.calls = calls;
d.requests = W.requests;
d.report = rap.warehouseReport(W);
d.checks = checks;
d.ids = W.ids;
d.states = [W.boxes.state];
d.where = [W.boxes.place];
d.rejected = [W.boxes.handoff];
d.problemIds = string({W.problems.boxId});
d.orderStates = [W.orders.state];
d.conditions = rap.flowCondition(d,false);
end
