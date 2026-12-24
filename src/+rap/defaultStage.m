function stage = defaultStage()
%DEFAULTSTAGE Default for direct calls to individual framework components.
c = rap.stageRegistry();
stage = c.stages(1);
end
