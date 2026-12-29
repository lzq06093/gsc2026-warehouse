function fleet = orbitFleet(map,from,to,u)
%ORBITFLEET Preserve discrete ownership and interpolate a single reserved step.
% Inputs - Island map, consecutive warehouse scenes, fraction in [0,1).
% Outputs - Vehicle centres, load and unavailable flags in robot number order.
% Units - Millimetres and logical flags.
% Errors - film:OrbitStep on discontinuity, duplicate endpoints or invalid time.
assert(isa(u,'double') && isscalar(u) && isreal(u) && u>=0 && u<1 && ...
    from.timeS+1==to.timeS && size(from.robots,1)==size(to.robots,1), ...
    'film:OrbitStep','Use adjacent ticks and a half-open fraction.');
a = cell2mat(from.robots(:,1:2));
b = cell2mat(to.robots(:,1:2));
n = size(a,1);
assert(n>=1 && size(unique(a,'rows'),1)==n && size(unique(b,'rows'),1)==n && ...
    all(sum(abs(b-a),2)<=1) && all(ismember(a,map.cells,'rows')) && all(ismember(b,map.cells,'rows')), ...
    'film:OrbitStep','Invalid fleet track.');
loaded = string(from.robots(:,3))~="";
fleet = [(a-0.5)*map.cellMm+(u*map.cellMm)*(b-a) double(loaded) cell2mat(from.robots(:,4))];
end
