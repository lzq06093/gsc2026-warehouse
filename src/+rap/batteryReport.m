function a = batteryReport(W)
%BATTERYREPORT Separate all recharge episodes from mandatory lockouts.
p = W.power;
tr = W.batteryLog;
denials = strings(1,size(tr.denials,1));
for i = 1:numel(denials)
    row = string(tr.denials(i,:));
    row(2) = "R"+row(2);
    denials(i) = join(row,"|");
end
a = struct('last',p.level,'minimum',p.minimum,'seconds',p.seconds,'sessions',p.sessions, ...
    'holds',tr.holds,'ready',tr.ready,'denials',denials);
end
