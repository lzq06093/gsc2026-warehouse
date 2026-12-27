function record = probeS10(name,folder,source,control)
%PROBES10 External schedules cannot influence the two operational runs.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
try
    stage = rap.stageS10();
    if name=="gate"
        rows = rap.checkpointRows(folder,stage.name,stage.jobs(1:end-1));
        record.details = rap.gate4Verdict(rows);
    else
        production = nargin==2;
        root = fileparts(fileparts(folder));
        if production
            series = rap.gate4Attempt();
            rap.gate4Spec(name,series);
            refPath = fullfile(root,'exception-reference',name+".json");
            if ~isfile(refPath)
                error('rap:Gate4Reference','No frozen control file.');
            end
            orders = rap.gateOrders(200);
            control = jsondecode(fileread(refPath,Encoding="UTF-8"));
        else
            series = "rehearsal";
            orders = source();
        end
        try
            [row,w] = rap.gate4Case(name,orders,series,control);
        catch ex
            if ~strcmp(ex.identifier,'rap:WarehouseStalled')
                rethrow(ex);
            end
            row = struct('name',name,'series',series,'stalled',true,'diagnostic',string(ex.message), ...
                'matched',false,'difference',"stalled",'equal',false,'repeat',strings(1,0),'data',struct());
        end
        record.details = row;
        if production && ~row.stalled && any(name==["b19" "b20"])
            rap.gate4Media(w,row,fullfile(root,'exception-media'));
        end
    end
    record.status = "passed";
catch ex
    record.diagnostic = "Exception probe failed ("+string(ex.identifier)+").";
    if nargin==2
        fprintf(2,'%s\n',getReport(ex,'extended','hyperlinks','off'));
    end
end
record.seconds = toc(timer);
end
