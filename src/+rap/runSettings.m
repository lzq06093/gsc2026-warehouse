function row = runSettings(order, configs)
%RUNSETTINGS Keep one ordered vector per measurement and discard the plans.
high = find([order.boxes.isHighRisk]);
m = numel(configs);
row = struct('orderId',order.orderId,'boxCount',numel(order.boxes), ...
    'highRiskCount',numel(high),'highRiskSequenceSum',sum(high), ...
    'configId',strings(1,m),'pallets',zeros(1,m),'erc',zeros(1,m), ...
    'issueCounts',zeros(1,m),'seconds',zeros(1,m));
for k = 1:m
    setting = configs(k);
    timer = tic;
    [~,result] = rap.runConfig(order,setting);
    row.seconds(k) = toc(timer);
    row.configId(k) = result.configId;
    row.pallets(k) = result.palletCount;
    row.erc(k) = result.erc;
    row.issueCounts(k) = result.issueCount;
end
end
