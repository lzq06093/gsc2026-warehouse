function record = probeS7(name,folder,source,extraObstacles)
%PROBES7 Keep each measured outcome, even if it fails a gate condition.
started = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
if nargin < 3
    source = @rap.gateOrders;
end
if nargin < 4
    extraObstacles = zeros(0,6);
end
try
    stage = rap.stageS7();
    jobs = stage.jobs(1:end-1);
    if name == "gate"
        rows = rap.checkpointRows(folder,stage.name,jobs);
        record.details = rap.recallVerdict(rows);
    else
        index = find(jobs == name,1);
        if isempty(index)
            error('rap:UnknownProbe','Unknown recall job.');
        end
        % Leave a failed audit intact. Never start another scenario after it.
        if index > 1 && isfile(fullfile(folder,"r01.mat"))
            prior = rap.checkpointRows(folder,stage.name,jobs(1:index-1));
            if any(arrayfun(@(r) ~isempty(r.issues),prior))
                error('rap:PriorAudit','An earlier episode requires review.');
            end
        end
        [scenario,ledger] = rap.recallScenario(source(200),index);
        station = rap.recallStation();
        timer = tic;
        [c,steps] = rap.runRecall(station,ledger);
        recallSeconds = toc(timer);
        timer = tic;
        [audit,issues] = rap.auditRecall(station,ledger,steps,c.ledger,extraObstacles);
        auditSeconds = toc(timer);
        outcome = "done";
        if steps(end).kind == "Handover"
            outcome = steps(end).reason;
        elseif steps(end).kind ~= "Close"
            error('rap:RecallEnd','Missing terminal action.');
        end
        counts = struct();
        for kind = ["Buffer" "MakeRoom" "Shift" "Extract" "PlaceBack" "Close" "Handover"]
            counts.(kind) = nnz([steps.kind] == kind);
        end
        record.details = struct('scenario',scenario,'audit',audit,'issues',issues, ...
            'outcome',outcome,'counts',counts,'recallSeconds',recallSeconds, ...
            'auditSeconds',auditSeconds,'layout',layout(ledger), ...
            'steps',trace(ledger,steps),'finalDeg',c.qDeg);
    end
    record.status = "passed";
catch ex
    record.diagnostic = "Recall probe failed ("+string(ex.identifier)+").";
end
record.seconds = toc(started);
end

function matrix = layout(L)
matrix = zeros(numel(L.boxes),7);
j = 0;
for p = 1:numel(L.pallets)
    [~,which] = ismember(L.pallets(p).boxIds,[L.boxes.boxId]);
    for n = 1:numel(which)
        i = which(n);
        j = j+1;
        matrix(j,:) = [p n i L.boxes(i).positionMm L.boxes(i).rotationDeg];
    end
end
end

function rows = trace(L,steps)
blank = struct('kind',"",'boxNumber',0,'fromMm',[],'toMm',[],'rotationDeg',[], ...
    'route',[],'yawDeg',[],'legs',[]);
rows = repmat(blank,1,numel(steps));
for k = 1:numel(steps)
    t = steps(k);
    rows(k).kind = t.kind;
    if ~ismissing(t.boxId)
        rows(k).boxNumber = find([L.boxes.boxId] == t.boxId,1);
        rows(k).fromMm = t.fromMm;
        rows(k).toMm = t.toMm;
        rows(k).rotationDeg = t.rotationDeg;
        rows(k).route = t.plan.route;
        rows(k).yawDeg = t.plan.yawDeg;
        rows(k).legs = t.plan.legs;
    end
end
end
