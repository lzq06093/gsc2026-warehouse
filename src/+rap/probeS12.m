function record = probeS12(name,folder)
%PROBES12 Record the complete E2 pilot observation or preserve its failure.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
try
    [order,index] = rap.pilotOrder(name);
    result = rap.budgetExperiment(order,index,true,true);
    rap.auditPoolBudget(result,index,numel(order.boxes),true);
    record.details = struct('label',"pilot",'experiment',"E2",'group',"tuning",'rank',index,'result',result);
    record.status = "passed";
catch ex
    record.diagnostic = "E2 pilot failed ("+string(ex.identifier)+").";
    fprintf(2,'%s\n',getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(timer);
end
