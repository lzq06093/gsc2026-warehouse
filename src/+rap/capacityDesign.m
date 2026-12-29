function spec = capacityDesign(group,index)
%CAPACITYDESIGN Private map parameters for fixed-supply sensitivity trials.
% Inputs - String group and one-based case number. No files are read.
% Outputs - Fixed control, tuning or synthetic label and local rack time.
% Units - Seconds and counts.
% Errors - rap:Capacity for a group or index outside the panel.
assert(isstring(group) && isscalar(group) && ismember(group,["synthetic" "tuning"]), ...
    'rap:Capacity','Use a synthetic or tuning case.');
m = rap.warehouseMap("islands");
times = [30 36 m.time.rackS 48 54 60];
fleets = 3:size(m.robots,1);
widths = 2:m.feedCount;
shape = [numel(times) numel(widths) numel(fleets)];
n = prod(shape);
last = 10*n;
if group=="synthetic"
    last = 1000;
end
assert(isa(index,'double') && isreal(index) && isscalar(index) && index>=1 && ...
    index<=last && index==fix(index),'rap:Capacity','Invalid case index.');
if group=="tuning"
    [r,w,f] = ind2sub(shape,1+mod(index-1,n));
    c = rap.flowPilotSpec("S16",ceil(index/n));
else
    c = rap.flowPilotSpec("S16",1);
    c(end) = 2027570000+index;
    perm = rap.seededOrder(512,c(end));
    f = 1+mod(perm(1),numel(fleets));
    w = 1+mod(perm(2),numel(widths));
    r = 1+mod(perm(3),numel(times));
    c(7) = double(mod(index,2)==0);
end
c(4) = fleets(f);
c(6) = widths(w);
spec = struct('label',"pilot",'group',group,'index',index,'control',c,'rackS',times(r));
end
