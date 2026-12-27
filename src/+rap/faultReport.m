function a = faultReport(W)
%FAULTREPORT Count calls, movements, current staff holds and restart waits.
tr = W.faultLog;
units = W.map.faultUnits;
times = W.fault.elapsed;
ongoing = isfinite(W.fault.down);
times(ongoing) = times(ongoing)+W.timeS-W.fault.down(ongoing);
down = units+"|"+string(times);
delays = strings(1,numel(tr.interrupted));
for j = 1:numel(delays)
    r = tr.interrupted(j);
    delays(j) = join([string(r.timeS) r.unit r.item string(r.delayS)],"|");
end
why = string({W.log([W.log.kind]=="Rescue").outcome});
for k = ["robot" "intake" "rack" "outbound" "cart"]
    calls.(k) = nnz(why==k);
end
a = struct('calls',calls,'manualMoves',numel(tr.handling),'handling',tr.handling, ...
    'held',sort(W.ids(W.fault.manual)),'downtime',down,'restart',delays, ...
    'reassignments',tr.reassignments,'retired',sort(units(W.fault.retired)));
end
