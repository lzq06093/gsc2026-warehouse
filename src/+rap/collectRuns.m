function runs = collectRuns(rows)
%COLLECTRUNS Assemble one checked row per order without sorting the inputs.
fields = {'orderId','boxCount','highRiskCount','highRiskSequenceSum', ...
    'configId','pallets','erc','issueCounts','seconds'};
if ~isstruct(rows) || isempty(rows) || ~isvector(rows) || ~all(isfield(rows,fields))
    error('rap:RunTable','Expected a vector of order results.');
end
ids = rows(1).configId;
n = numel(rows);
m = numel(ids);
runs = struct('orderId',strings(n,1),'configId',ids,'pallets',zeros(n,m),'erc',zeros(n,m));
for i = 1:n
    r = rows(i);
    if ~isstring(r.orderId) || ~isscalar(r.orderId) || ~isequal(r.configId,ids) || ...
            ~finiteRow(r.boxCount,1) || ~finiteRow(r.highRiskCount,1) || ...
            ~finiteRow(r.highRiskSequenceSum,1) || ~finiteRow(r.pallets,m) || ...
            ~finiteRow(r.erc,m) || ~finiteRow(r.seconds,m) || ~finiteRow(r.issueCounts,m) || ...
            any(r.issueCounts ~= 0)
        error('rap:RunTable','Invalid result or inconsistent configuration order.');
    end
    runs.orderId(i) = r.orderId;
    runs.pallets(i,:) = r.pallets;
    runs.erc(i,:) = r.erc;
end
rap.gateSettings(runs);
end

function ok = finiteRow(x,m)
ok = isnumeric(x) && isreal(x) && isequal(size(x),[1 m]) && all(isfinite(x));
end
