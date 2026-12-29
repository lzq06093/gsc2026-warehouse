function groups = figureSamples(values)
%FIGURESAMPLES Keep individual pallets on small panels. Bound the SVG and CSV for larger panels.
%   Inputs - Series of plot values.
%   Outputs - Display groups for exact points or bounded aggregation.
%   Units - same scale as the series.
%   Errors - MATLAB validation or assertion failures can occur.
% Columns are rate, rank, pallet, four costs, pallet multiplicity and total orders.
n = size(values,1);
assert(n>=1 && size(values,2)==7 && all(isfinite(values),'all') && all(values(:,1)==values(1,1)));
orders = numel(unique(values(:,2)));
width = ceil(n/160);
if width==1
    groups = [values ones(n,1) repmat(orders,n,1)];
    return
end
v = sortrows(values,[4 2 3]);
groups = zeros(ceil(n/width),9);
for i = 1:size(groups,1)
    idx = (i-1)*width+1:min(n,i*width);
    groups(i,:) = [v(1,1) 0 i mean(v(idx,4:7),1) numel(idx) orders];
end
end
