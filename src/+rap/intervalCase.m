function row = intervalCase(h,j,i)
%INTERVALCASE One outer data set and 10000 inner paired bootstrap replicates.
%   Inputs - Distribution, sample-size index and trial number.
%   Outputs - Resampled intervals and coverage evidence.
%   Units - indices and normalized contrasts.
%   Errors - Local identifiers include rap:IntervalIndex.
persistent setup
if isempty(setup)
    p = rap.analysisPlan();
    setup = p.study;
end
assert(ismember(h,1:numel(setup.shapes)) && ismember(j,1:numel(setup.sizes)) && ...
    ismember(i,1:setup.trials),'rap:IntervalIndex','Out of range.');
n = setup.sizes(j);
shape = setup.shapes(h);
code = 100000*h+10000*j+i;
a = setup.sampleBase+code;
b = setup.bootstrapBase+code;
up = rap.seededUniform(n,a)<shape.pUpper;
population = repmat(shape.lower,n,1);
population(up) = shape.upper;
truth = (1-shape.pUpper)*shape.lower+shape.pUpper*shape.upper;
r = rap.pairedSummary(population,zeros(n,1),b);
row = [n i a b nnz(up) truth r.mean r.median r.better r.worse r.tied r.worst ...
    r.acceleration r.bias r.usable double(r.constant) r.percentile r.bca r.studentized];
end
