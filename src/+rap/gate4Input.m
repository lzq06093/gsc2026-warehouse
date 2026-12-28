function h = gate4Input(in,opts,plan,ordinals,script)
%GATE4INPUT Fingerprint physical orders and exogenous controls, excluding policy.
% The fixed selector offsets all non-rehearsal slots. Practice uses tuning risk ordinals.
if plan.series=="practice"
    tuning = plan.ranks>0;
    ordinals(tuning) = plan.ranks(tuning);
end
lines = join(["gate4" string([plan.seed opts.robots opts.slotCount])],"|");
for j = 1:numel(in)
    entry = in(j);
    order = entry.order;
    b = order.boxes;
    lines(end+1) = join(["order" string([plan.ranks(j) ordinals(j)]) order.orderId ...
        string([entry.knownS entry.dueS]) entry.class string(numel(b))],"|");
    for i = 1:numel(b)
        lines(end+1) = join([string([i b(i).lengthMm b(i).widthMm b(i).heightMm]) ...
            string(num2hex(double(b(i).weightKg))) string([double(b(i).isHighRisk) entry.arrivalS(i)])],"|");
    end
end
h = rap.gate4Hash(join([lines script],newline)+newline);
end
