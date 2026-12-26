function record = probeS9(name,folder,source,reference)
%PROBES9 Evaluate an unchanged scenario, independent of its qualification.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
try
    stage = rap.stageS9();
    series = rap.flowAttempts();
    if name=="gate"
        rows = rap.checkpointRows(folder,stage.name,stage.jobs(1:end-1));
        record.details = rap.flowVerdict(rows);
    else
        s = find(stage.jobs(1:end-1)==name,1);
        if isempty(s)
            error('rap:UnknownProbe','Unknown flow job.');
        end
        if nargin<3
            if series=="repeat"
                orders = rap.gateOrders(120);
            else
                orders = rap.gateOrders(60);
            end
        else
            orders = source();
        end
        row = struct('index',s,'series',series,'stalled',false,'diagnostic',"", ...
            'matched',false,'difference',"",'data',struct());
        try
            d = rap.flowCase(orders,s,series);
            if nargin<4
                file = fullfile(fileparts(fileparts(folder)),'flow-reference',name+".json");
                reference = jsondecode(fileread(file,Encoding="UTF-8"));
            end
            [row.matched,row.difference] = rap.flowCrosscheck(d,reference);
            d.conditions = rap.flowCondition(d,row.matched);
            row.data = d;
        catch ex
            if ~strcmp(ex.identifier,'rap:WarehouseStalled')
                rethrow(ex);
            end
            row.stalled = true;
            row.diagnostic = string(ex.message);
        end
        record.details = row;
    end
    record.status = "passed";
catch ex
    record.diagnostic = "Flow probe failed ("+string(ex.identifier)+").";
end
record.seconds = toc(timer);
end
