function c = stageRegistry()
%STAGEREGISTRY Registered stages in execution order; labels only.
[c.codeVersion,versions] = rap.codeVersion();
c.stages = [rap.stageS1(),rap.stageS2()];
c.stages(1).computeVersion = versions.S1;
c.stages(2).computeVersion = versions.S2;
c.s1Jobs = c.stages(1).jobs;
end
