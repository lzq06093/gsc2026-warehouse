function record = probeS19(name,~)
%PROBES19 Record both readouts from each walk in one tuning checkpoint.
%   Inputs - Local tuning job name and unused checkpoint folder.
%   Outputs - Pilot observations with all proposals and full selected plans.
%   Units - Expected moves, seconds, millimetres and pallet counts.
%   Errors - A failed input, plan or audit is recorded as a failed job.
timer = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
try
    [order,rank] = rap.pilotOrder(name);
    runs = rap.searchExperiment(order,rank,100);
    record.details = struct('label',"pilot",'group',"tuning",'rank',rank,'recallRate',0.03,'runs',runs);
    record.status = "passed";
catch ex
    record.diagnostic = "Search pilot failed ("+string(ex.identifier)+").";
    fprintf(2,'%s\n',getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(timer);
end
