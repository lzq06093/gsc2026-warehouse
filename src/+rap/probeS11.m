function record = probeS11(name,folder)
%PROBES11 Record the complete E1 pilot observation or preserve its failure.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
try
    [order,index] = rap.pilotOrder(name);
    result = rap.ercExperiment(order,index);
    record.details = struct('label',"pilot",'experiment',"E1",'group',"tuning",'rank',index,'result',result);
    record.status = "passed";
catch ex
    record.diagnostic = "E1 pilot failed ("+string(ex.identifier)+").";
    fprintf(2,'%s\n',getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(timer);
end
