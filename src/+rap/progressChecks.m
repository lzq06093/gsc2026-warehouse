function out = progressChecks(w)
%PROGRESSCHECKS Test the hypotheses independently of lane and route choice.
m = w.map;
out.home = homePaths(m);
out.requests = numel(w.requests);
out.calls = numel(w.armCalls);
out.ticks = numel(unique([w.log.timeS]));
arms = w.armCalls;
% Extraction service is exclusive. Time on the stand may extend after a
% failure, so use the recorded start and the finite planned service bound.
for i = 1:numel(arms)
    cost = arms(i).reply.takesS;
    assert(isfinite(cost) && cost>=0 && cost<=m.time.limitS && ~isempty(arms(i).wanted));
    if i>1
        assert(arms(i).timeS>=arms(i-1).timeS+arms(i-1).reply.takesS);
    end
end
% Every completed supply trip from an output has a destination. Return
% jobs use the explicit return stop, including diversions after assignment.
out.input = 0;
out.output = 0;
for j = w.jobs
    if j.kind=="Store"
        assert(ismember(j.toPlace,m.rackIn),'test:StallInput','Missing input belt.');
        out.input = out.input+1;
    elseif ismember(j.fromPlace,m.rackOut)
        assert(ismember(j.toPlace,[m.feedList "RET"]),'test:StallOutput','Missing reserved destination.');
        out.output = out.output+1;
    end
end
out.feed = 0;
for e = w.log([w.log.kind]=="Place")
    station = str2double(extractAfter(e.robotId,1));
    match = find([w.jobs.boxId]==e.boxId & [w.jobs.droppedS]<=e.timeS,1,'last');
    assert(~isempty(match) && any(m.feedNames(station,:)==w.jobs(match).toPlace), ...
        'test:StallFeed','Placement has no matching delivery.');
    out.feed = out.feed+1;
end
% validateWarehouse already checks every intermediate slot and conveyor
% state. Its per-tick checks run in flowRun even on the large trials.
end

function count = homePaths(m)
persistent prior
if ~isempty(prior) && isequal(prior.cells,m.cells) && isequal(prior.graph,m.distance) && ...
        isequal(prior.homes,m.robots)
    count = prior.count;
    return
end
count = 0;
for j = 1:size(m.robots,1)
    free = ~ismember(m.cells,m.robots,'rows');
    reachable = all(m.cells==m.robots(j,:),2);
    free = free | reachable;
    while true
        more = free & any(m.distance(:,reachable)==1,2);
        if all(~more | reachable)
            break
        end
        reachable = reachable | more;
    end
    assert(isequal(reachable,free),'test:Stall','Home reachability failed.');
    count = count+nnz(reachable);
end
prior = struct('cells',m.cells,'graph',m.distance,'homes',m.robots,'count',count);
end
