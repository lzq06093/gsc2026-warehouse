function [w,data] = demoWarehouse()
%DEMOWAREHOUSE Recompute synthetic B20 with every exception group active.
%   Inputs - No arguments.
%   Outputs - The synthetic B20 warehouse and its matched evidence.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Local identifiers include demo:Replay.
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
z = jsondecode(fileread(fullfile(root,'tests','fixtures','walkthrough_b20.json'),Encoding="UTF-8"));
assert(string(z.name)=="b20" && z.number==numel(rap.gate4Jobs()),'demo:Replay','Unexpected rehearsal input.');
orders = rap.gate4Synthetic(z);
[row,w] = rap.gate4Case("b20",orders,"rehearsal",z.reference);
data = row.data;
assert(row.matched && row.equal && all(data.faultChecks) && data.method=="twoway" && ...
    isfield(w,'cartTrace') && isfield(w,'batteryLog') && isfield(w,'oversize'), ...
    'demo:Replay','The floor or its recorded dispositions differ.');
side = w.oversize;
expected = side.positions;
observed = rap.demoTravel(side.legs,side.map.centerMm(side.map.in),expected(:,1).');
assert(max(abs(observed-expected(:,4).'))<=1e-8,'demo:Replay','Side-aisle path failed its integer clock check.');
end
