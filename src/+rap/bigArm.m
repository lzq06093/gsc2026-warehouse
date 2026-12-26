function a = bigArm()
%BIGARM Published catalog limits and explicit static-screen assumptions.
a.model = "M-710iC/50";
a.manufacturer = "FANUC";
a.source = "https://www.fanucamerica.com/products/robot/m-710ic-50";
a.sourceDate = "2026-12-26";
a.payloadKg = 50;
a.reachMm = 2050;
a.axes = 6;
a.bodyKg = 560;
a.wristNm = [206 206 127];
a.speedDegS = [175 175 175 250 250 355];
a.unknown = ["link dimensions" "wrist load diagram"];
a.toolKg = 8;
a.toolOffsetMm = 100;
a.j5FlangeMm = 200;
a.forkOffsetMm = 200;
a.derate = 0.95;
end
