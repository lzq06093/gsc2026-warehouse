function record = probeS13(name,folder)
%PROBES13 Record the complete E4 pilot observation or preserve its failure.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
try
    [order,index] = rap.pilotOrder(name);
    result = rap.repairExperiment(order,index,false,true);
    record.details = struct('label',"pilot",'experiment',"E4",'group',"tuning",'rank',index,'result',result);
    record.status = "passed";
catch ex
    record.diagnostic = "E4 pilot failed ("+string(ex.identifier)+").";
    fprintf(2,'%s\n',getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(timer);
end
