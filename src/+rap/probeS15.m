function record = probeS15(name,folder)
%PROBES15 Restrict each warehouse to five authorized anonymous ranks.
record = rap.flowPilotProbe("S15",name,folder);
end
