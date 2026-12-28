function [d,counts] = flowPilotTrace(W,in,opts,meta)
%FLOWPILOTTRACE Replay the warehouse and keep the full history outside summaries.
m = W.map;
log = W.log;
d = struct('inputSha',meta.inputSha,'swaps',meta.swaps,'arrivals',[in.arrivalS],'ids',W.ids);
kind = [log.kind].';
blank = kind=="";
kind(blank) = reshape([log(blank).type],[],1);
why = [log.outcome].';
why(why=="done") = "";
d.events = join([string(str2double(extractAfter([log.eventId].',3))) string([log.timeS].') kind ...
    [log.robotId].' [log.boxId].' [log.palletId].' [log.orderId].' [log.place].' why],"|",2).';
jobs = W.jobs;
d.jobs = strings(1,0);
if ~isempty(jobs)
    d.jobs = join([[jobs.kind].' string([jobs.robot].') [jobs.boxId].' string([vertcat(jobs.fromCell) ...
        vertcat(jobs.toCell) [jobs.assignedS].' [jobs.pickedS].' [jobs.droppedS].']) ...
        [jobs.fromPlace].' [jobs.toPlace].'],"|",2).';
end
d.decks = strings(1,numel(W.deckLog));
for j = 1:numel(W.deckLog)
    a = W.deckLog(j);
    fields = [string(a.timeS) a.palletId a.why string(a.stacked)];
    if ~isempty(a.boxes)
        parts = [[a.boxes.boxId].' string([vertcat(a.boxes.xyzMm) [a.boxes.rotationDeg].'])];
        fields = [fields join(parts,",",2).'];
    end
    d.decks(j) = join(fields,"|");
end
d.tracks = strings(1,numel(W.paths));
for j = 1:numel(W.paths)
    xy = diff(W.paths{j},1,1);
    symbols = 'SW.EN';
    seq = symbols(3+xy(:,1)+2*xy(:,2));
    first = [1 find(diff(double(seq))~=0)+1];
    d.tracks(j) = join(string(diff([first numel(seq)+1]))+string(cellstr(seq(first).')).',"");
end
d.delay = zeros(0,8);
if isfield(W,'jitter')
    d.delay = W.jitter.service;
end
d.requests = W.requests;
d.states = [W.boxes.state];
d.locations = [W.boxes.place];
d.rejected = [W.boxes.handoff];
d.report = rap.warehouseReport(W);
d.admissions = d.report.heavyZone.admissions;
d.bargains = strings(1,0);
d.calls = cell(1,numel(W.armCalls));
d.problemIds = string({W.problems.boxId});
observed = [W.boxes.boxId];
counts = struct('lost',nnz(~ismember(W.ids,observed)),'duplicate',numel(observed)-numel(unique(observed)), ...
    'collisions',0,'unstable',0,'mismatches',0,'armMoves',0,'computeS',0);
issues = rap.validateWarehouse(W);
traffic = rap.auditTraffic(m,W);
counts.collisions = counts.collisions+nnz(contains(traffic,"shared step endpoint"));
issues = [issues;traffic;rap.auditIslands(m,in,opts.recalls,opts.labels,W)];
if isfield(W,'power')
    issues = [issues;rap.auditBattery(m,W.paths,jobs,log,W.batteryLog)];
end
rap.auditJitter(m,opts,W.ids,log,jobs,W.paths,d.delay,W.reroutes);
if isfield(W,'supply')
    issues = [issues;rap.auditSupply(m,in,log,W.deckLog,W.paths,W.supply,W.bargains,W.supplyTrace)];
    d.bargains = rap.supplyText(W.bargains);
    counts.computeS = sum([W.bargains.seconds]);
end
for k = 1:numel(W.armCalls)
    call = W.armCalls(k);
    if call.arm==m.bigLane
        steps = call.moves;
    else
        proof = call.reply.proof;
        counts.collisions = counts.collisions+proof.audit.collisions;
        counts.unstable = counts.unstable+proof.audit.unstable;
        counts.mismatches = counts.mismatches+proof.audit.mismatches;
        for issue = proof.issues
            issues(end+1,1) = join(["Recall" string(issue.step) issue.quantity string(issue.value)],"|");
        end
        steps = proof.steps;
    end
    types = string({steps.kind});
    counts.armMoves = counts.armMoves+nnz(ismember(types,["Extract" "Buffer" "Shift" "MakeRoom" "PlaceBack"]));
    d.calls{k} = struct('timeS',call.timeS,'palletId',call.palletId,'station',call.arm, ...
        'wanted',call.wanted,'takesS',call.reply.takesS,'steps',steps);
end
counts.issues = issues;
counts.flags = rap.progressReport(W).flags;
end
