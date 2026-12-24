function settings = gateSettings(runs)
%GATESETTINGS Shared comparison constants and optional run table validation.
settings = struct('tieTolerance',1e-9,'resamples',10000,'bootstrapSeed',20270108, ...
    'maxOverLimitShare',0.02);
if nargin == 0
    return
end
if ~isstruct(runs) || ~isscalar(runs) || ...
        ~isequal(fieldnames(runs),{'orderId';'configId';'pallets';'erc'}) || ...
        ~validIds(runs.orderId) || ~iscolumn(runs.orderId) || ...
        ~validIds(runs.configId) || ~isrow(runs.configId) || runs.configId(1) ~= "B0"
    error('rap:RunTable','Expected unique order and configuration IDs, starting with B0.');
end
shape = [numel(runs.orderId) numel(runs.configId)];
if ~validMatrix(runs.pallets,shape) || any(runs.pallets <= 0 | runs.pallets ~= fix(runs.pallets),'all') || ...
        ~validMatrix(runs.erc,shape) || any(runs.erc < 0,'all')
    error('rap:RunTable','Expected positive integer counts and finite nonnegative costs matching the IDs.');
end
end

function ok = validIds(ids)
ok = isstring(ids) && isvector(ids) && ~isempty(ids) && ~any(ismissing(ids)) && ...
    all(strlength(strip(ids)) > 0) && numel(unique(ids)) == numel(ids);
end

function ok = validMatrix(x,shape)
ok = isnumeric(x) && isreal(x) && isequal(size(x),shape) && all(isfinite(x),'all');
end
