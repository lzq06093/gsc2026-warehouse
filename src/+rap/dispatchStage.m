function [summary,archive] = dispatchStage(root, requested, c)
%DISPATCHSTAGE Stop at the first unfinished stage unless explicitly selected.
summary = [];
archive = '';
requested = string(requested);
names = [c.stages.name];
if ~isscalar(requested) || ismissing(requested) || ...
        (requested ~= "" && ~ismember(requested,names))
    error('rap:UnknownStage','Choose one of the registered stages: %s.',join(names,", "));
end
prior = true;
for k = 1:numel(c.stages)
    stage = c.stages(k);
    if requested == stage.name
        mode = "explicit";
    else
        store = rap.StageStore(root,c.codeVersion,version,stage);
        done = store.isComplete();
        if requested ~= "" || done
            prior = prior && done;
            continue
        end
        mode = "automatic";
    end
    [summary,archive] = rap.runStage(root,stage.probe,stage,mode,prior,[],c.codeVersion);
    return
end
end
