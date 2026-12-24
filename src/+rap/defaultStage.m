function stage = defaultStage()
%DEFAULTSTAGE Default for direct calls to individual framework components.
c = rap.config();
stage = c.stages(1);
end
