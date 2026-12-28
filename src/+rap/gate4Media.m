function pathName = gate4Media(w,row,folder)
%GATE4MEDIA Preserve the observed scene, independently of later code changes.
assert(any(row.name==["b19" "b20"]) && ~row.stalled);
if ~isfolder(folder)
    mkdir(folder);
end
pathName = fullfile(folder,row.name+".mat");
if isfile(pathName)
    prior = load(pathName,'inputSha','eventSha');
    assert(prior.inputSha==row.data.inputSha && prior.eventSha==rap.gate4Hash(join(row.data.events,newline)));
    return
end
inputSha = row.data.inputSha;
eventSha = rap.gate4Hash(join(row.data.events,newline));
name = row.name;
series = row.series;
orders = [w.orders.orderId];
map = rmfield(w.map,'travel');
last = w.timeS;
movedAt = zeros(1,0);
if isfield(w,'oversize')
    last = w.oversize.combinedEndS;
    movedAt = row.data.arrivals(ismember(row.data.ids,w.oversize.sentAsItem));
end
events = w.log;
selected = ismember([events.type],["RobotFailure" "RobotRecovery" "OrderChange" "RecallRequest" ...
    "AisleClosure" "AisleReopening"]) | ismember([events.outcome],["unreadable" "mismatch"]);
focus = unique([[events(selected).timeS] [w.requests.endedS]]);
focus = focus(isfinite(focus));
times = unique([round(linspace(0,last,min(last+1,660))) reshape(focus+(-6:6).',1,[])]);
times = times(times>=0 & times<=last);
scenes = rap.warehouseScene(w,times);
ordinary = numel(w.ids)-sum(times(:)>=reshape(movedAt,1,[]),2);
assert(all(sum(vertcat(scenes.counts),2)==ordinary));
assert(scenes(end).counts(end)==nnz(row.data.states=="Shipped"));
timeline = [events(selected).timeS];
facts = strings(size(timeline));
j = 0;
for e = events(selected)
    j = j+1;
    switch e.type
        case "RobotFailure"
            facts(j) = e.robotId+" paused";
        case "RobotRecovery"
            facts(j) = e.robotId+" back online";
        case "RecallRequest"
            facts(j) = "Recall "+e.boxId;
        case "OrderChange"
            facts(j) = "Order change "+e.orderId;
        case "AisleClosure"
            facts(j) = "Aisle closed";
        case "AisleReopening"
            facts(j) = "Aisle reopened";
        otherwise
            facts(j) = "Label failure "+e.boxId;
    end
end
tmp = string(tempname(folder))+".mat";
save(tmp,'map','name','series','orders','times','scenes','focus','inputSha','eventSha','timeline','facts','-v7');
movefile(tmp,pathName);
end
