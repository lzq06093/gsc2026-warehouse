function [out,d,W] = flowObservation(in,opts,meta)
%FLOWOBSERVATION A failed result remains in the design. Never drop a row.
start = tic;
d = struct();
W = [];
out = struct('label',"pilot",'method',opts.supply,'status',"error",'diagnostic',"", ...
    'inputSha',meta.inputSha,'seconds',0,'metrics',struct(),'traceSha',"");
try
    m = rap.warehouseMap("islands");
    W = rap.runWarehouse(m,in,opts);
    simulation = toc(start);
    [d,c] = rap.flowPilotTrace(W,in,opts,meta);
    r = d.report;
    orders = r.orders;
    a = rap.flowPilotCosts(meta.truth,W.boxes,W.deckLog);
    a.sealS = max([0 [orders.closedS]],[],'omitmissing');
    a.pallets = sum([orders.pallets]);
    a.extra = r.recalls.extraPallets+r.recalls.splitPallets;
    a.lateness = [orders.lateS];
    a.lateness(isnan(a.lateness) & [orders.state]=="Empty") = 0;
    a.lateS = sum(a.lateness);
    a.waitS = -1;
    a.emptyS = -1;
    if meta.control(3)>0
        window = W;
        window.priorityTrace.admissions = W.admitLog;
        usage = rap.supplyMetrics(window);
        a.waitS = usage.waitS;
        a.emptyS = usage.emptyS;
    end
    a.calls = zeros(1,6);
    a.manualMoves = 0;
    if isfield(r,'faults')
        q = r.faults.calls;
        a.calls(1:5) = [q.robot q.intake q.rack q.outbound q.cart];
        a.manualMoves = r.faults.manualMoves;
    end
    a.calls(6) = r.recalls.failedRuns;
    a.moves = nnz(ismember([W.log.kind],["Unload" "Shelve" "Retrieve" "Drop" "Place" "Sort"]))+c.armMoves;
    a.human = sum(a.calls);
    a.rejected = sum([orders.held]);
    a.held = sum([orders.withHuman]);
    a.requests = r.recalls.accepted;
    a.completed = r.recalls.completed;
    a.endedS = -1;
    if numel(W.requests)==1 && W.requests(1).state=="Completed"
        a.endedS = W.requests(1).endedS;
    end
    a.events = numel(W.log);
    a.jobs = numel(W.jobs);
    a.reroutes = W.reroutes;
    a.lost = c.lost;
    a.duplicate = c.duplicate;
    a.collisions = c.collisions;
    a.stalled = any(c.flags);
    a.negotiationS = c.computeS;
    a.simulationS = simulation;
    d.checks = c;
    d.label = "pilot";
    out.metrics = a;
    out.status = "ok";
    if a.stalled
        out.status = "stalled";
        out.diagnostic = "rap:WarehouseStalled";
    elseif ~isempty(c.issues) || any([c.unstable c.mismatches a.lost a.duplicate a.collisions]) || ...
            any(~isfinite(a.lateness)) || ~isempty(W.events) || numel(W.requests)~=numel(opts.recalls)
        out.status = "invalid";
        out.diagnostic = "rap:FlowPilotAudit";
        fprintf(2,'Observation did not pass replay.\n');
        disp(c.issues);
    end
catch ex
    out.diagnostic = string(ex.identifier);
    if out.diagnostic=="rap:WarehouseStalled"
        out.status = "stalled";
    end
    fprintf(2,'%s\n',getReport(ex,'extended','hyperlinks','off'));
end
out.seconds = toc(start);
end
