function d = executionSource(W)
%EXECUTIONSOURCE Reduce a live island result or normalize a saved v35 history.
if isfield(W,'log')
    assert(W.map.layout=="islands" && isempty(W.events),'rap:ExecutionInput','Expected completed island history.');
    d.report = rap.warehouseReport(W);
    d.paths = W.paths;
    d.ids = W.ids;
    d.where = [W.boxes.place];
    d.states = [W.boxes.state];
    L = W.log;
    kind = string({L.kind});
    type = string({L.type});
    kind(kind=="") = type(kind=="");
    why = [L.outcome];
    why(why=="done") = "";
    d.events = join([string(str2double(extractAfter([L.eventId].',3))) string([L.timeS].') kind.' ...
        [L.robotId].' [L.boxId].' [L.palletId].' [L.orderId].' [L.place].' why.'],"|",2);
    jobs = W.jobs;
    d.jobs = join([[jobs.kind].' string([jobs.robot].') [jobs.boxId].' string([vertcat(jobs.fromCell) ...
        vertcat(jobs.toCell) [jobs.assignedS].' [jobs.pickedS].' [jobs.droppedS].']) ...
        [jobs.fromPlace].' [jobs.toPlace].'],"|",2);
    d.decks = strings(1,numel(W.deckLog));
    for j = 1:numel(W.deckLog)
        a = W.deckLog(j);
        fields = [string(a.timeS) a.palletId a.why string(a.stacked)];
        for b = a.boxes
            fields(end+1) = join([b.boxId string([b.xyzMm b.rotationDeg])],",");
        end
        d.decks(j) = join(fields,"|");
    end
else
    d = W;
    m = rap.warehouseMap("islands");
    tracks = string(W.tracks);
    assert(numel(tracks)==size(m.robots,1),'rap:ExecutionInput','Wrong fleet.');
    for r = 1:numel(tracks)
        words = regexp(char(tracks(r)),'([1-9][0-9]*)([SW.EN])','tokens');
        fields = reshape(string([words{:}]),2,[]).';
        assert(join(fields(:,1)+fields(:,2),"")==tracks(r),'rap:ExecutionInput','Malformed track.');
        [~,dir] = ismember(fields(:,2),["S" "W" "." "E" "N"]);
        steps = [0 -1;-1 0;0 0;1 0;0 1];
        delta = repelem(steps(dir,:),str2double(fields(:,1)),1);
        d.paths{r} = m.robots(r,:)+[0 0;cumsum(delta)];
    end
end
d.events = reshape(string(d.events),[],1);
d.jobs = reshape(string(d.jobs),[],1);
d.decks = reshape(string(d.decks),[],1);
d.ids = reshape(string(d.ids),1,[]);
d.states = reshape(string(d.states),1,[]);
d.where = reshape(string(d.where),1,[]);
d.e = split(d.events,"|",2);
assert(size(d.e,2)==9 && numel(unique(d.e(:,1)))==numel(d.events) && ...
    issorted(str2double(d.e(:,2))),'rap:ExecutionInput','Unordered event log.');
d.t = str2double(d.e(:,2));
d.orders = reshape(d.report.orders,1,[]);
end
