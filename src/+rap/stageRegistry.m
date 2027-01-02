function c = stageRegistry()
%STAGEREGISTRY Registered stages in execution order; labels only.
[c.codeVersion,versions] = rap.codeVersion();
c.stages = [rap.stageS1(),rap.stageS2(),rap.stageS4(),rap.stageS5(),rap.stageS6(),rap.stageS7(),rap.stageS8(),rap.stageS9(),rap.stageS10(),rap.stageS11(),rap.stageS12(),rap.stageS13(),rap.stageS14(),rap.stageS15(),rap.stageS16(),rap.stageS17(),rap.stageS18(),rap.stageS19()];
c.stages(1).computeVersion = versions.S1;
c.stages(2).computeVersion = versions.S2;
c.stages(3).computeVersion = versions.S4;
c.stages(4).computeVersion = versions.S5;
c.stages(5).computeVersion = versions.S6;
c.stages(6).computeVersion = versions.S7;
c.stages(7).computeVersion = versions.S8;
c.stages(8).computeVersion = versions.S9;
c.stages(9).computeVersion = versions.S10;
c.stages(10).computeVersion = versions.S11;
c.stages(11).computeVersion = versions.S12;
c.stages(12).computeVersion = versions.S13;
c.stages(13).computeVersion = versions.S14;
c.stages(14).computeVersion = versions.S15;
c.stages(15).computeVersion = versions.S16;
c.stages(16).computeVersion = versions.S17;
c.stages(17).computeVersion = versions.S18;
c.stages(18).computeVersion = versions.S19;
c.s1Jobs = c.stages(1).jobs;
end
