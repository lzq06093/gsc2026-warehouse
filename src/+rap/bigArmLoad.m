function load = bigArmLoad(box)
%BIGARMLOAD Check overhead payload and bottom support torque separately.
a = rap.bigArm();
if ~isstruct(box) || ~isscalar(box) || ~all(isfield(box,{'lengthMm','widthMm','weightKg'}))
    error('rap:HeavyInput','Expected one package.');
end
for key = ["lengthMm" "widthMm" "weightKg"]
    v = box.(key);
    if ~isa(v,'double') || ~isreal(v) || ~isscalar(v) || ~isfinite(v) || v<=0
        error('rap:HeavyInput','Invalid size or mass.');
    end
end
L = max(box.lengthMm,box.widthMm);
load.overheadKg = a.derate*a.payloadKg-(box.weightKg+a.toolKg);
load.forkNm = a.derate*a.wristNm(2)-9.81*(box.weightKg*(a.j5FlangeMm+a.forkOffsetMm+L/2)+ ...
    a.toolKg*(a.j5FlangeMm+a.toolOffsetMm))/1000;
load.overhead = load.overheadKg>=-1e-6;
load.fork = load.forkNm>=-1e-6;
load.ok = load.overhead && load.fork;
end
