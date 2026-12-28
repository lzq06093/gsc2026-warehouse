function data = flowExperiment(stage,index,orders,folder)
%FLOWEXPERIMENT The room, release order and treatment are frozen in the recipe.
control = rap.flowPilotSpec(stage,index);
[in,opts,meta] = rap.flowPilotInput(control,orders);
data = struct('label',"pilot",'group',"tuning",'stage',stage,'index',index, ...
    'control',control,'targets',zeros(0,8),'swaps',meta.swaps,'runs',struct([]));
if stage=="S14"
    policy = ["fixed" "oneway" "twoway"];
elseif stage=="S15"
    policy = "fixed";
else
    policy = repmat("fixed",1,22);
end
ids = [meta.truth.boxId];
for k = 1:numel(policy)
    opts.supply = policy(k);
    missing = false;
    if stage=="S16" && k>1
        draw = data.targets(k-1,:);
        missing = draw(3)==0;
        if ~missing
            opts.recalls = struct('boxId',ids(draw(3)),'timeS',draw(6));
        end
    end
    if missing
        observation = struct('label',"pilot",'method',"fixed",'status',"unavailable", ...
            'diagnostic',"No common carton",'inputSha',meta.inputSha,'seconds',0, ...
            'metrics',struct(),'traceSha',"");
    else
        [observation,history,W] = rap.flowObservation(in,opts,meta);
        if stage=="S16" && k==1
            spans = zeros(0,4);
            if observation.status=="ok"
                spans = rap.flowDwell(W,meta.plan.knownS);
            end
            data.targets = rap.flowPilotTargets(spans,repelem(1:numel(in),arrayfun(@(x)numel(x.order.boxes),in)),control(end));
        end
        if observation.status~="ok"
            fprintf('pilot %s %03d action %d %s %s\n',stage,index,k,observation.status,observation.diagnostic);
        end
        text = jsonencode(history);
        observation.traceSha = rap.gate4Hash(text);
        if strlength(string(folder))>0
            path = fullfile(folder,"receipts");
            if ~isfolder(path)
                mkdir(path);
            end
            % Content-addressed files keep a retry distinct from an interrupted record.
            file = fullfile(path,observation.traceSha+".json");
            if isfile(file)
                assert(strcmp(fileread(file),text),'rap:FlowPilot','Trace conflict.');
            else
                rap.StageStore.writeText(file,text,stage);
            end
        end
    end
    if k==1
        data.runs = observation;
    else
        data.runs(k) = observation;
    end
end
data.summary = rap.flowPilotSummary(stage,data.runs,data.targets,ids);
end
