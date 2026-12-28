function record = flowPilotProbe(stage,name,folder)
%FLOWPILOTPROBE A recorded failed trial differs from a broken checkpoint.
t = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
try
    index = str2double(extractAfter(name,1));
    assert(name==compose("w%03d",index),'rap:FlowPilot','Bad warehouse index.');
    control = rap.flowPilotSpec(stage,index);
    for j = 1:5
        group(j) = rap.pilotOrder(compose("o%03d",5*(control(1)-1)+j));
    end
    record.details = rap.flowExperiment(stage,index,group,folder);
    record.status = "passed";
catch ex
    record.diagnostic = "Warehouse pilot failed ("+string(ex.identifier)+").";
    fprintf(2,'%s\n',getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(t);
end
