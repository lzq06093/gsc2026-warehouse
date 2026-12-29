function out = opposingRoutes(m,seed)
%OPPOSINGROUTES A separate two-robot probe at the two active feed strips.
%   Inputs - Island map and seed.
%   Outputs - Start positions, routes and times for an opposing pair.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Local identifiers include test:Stall.
slots = rap.seededOrder(m.feedCount,seed+84000);
a = m.lanes(m.feeds(1,slots(1)),:);
b = m.lanes(m.feeds(2,slots(2)),:);
[paths,times] = rap.settleRoutes(m,0,{a b},{b a},[1 2]);
assert(~any(cellfun(@isempty,times)),'test:Stall','Opposing routes did not resolve.');
out = struct('positions',[a;b],'times',[times{:}],'paths',strings(1,2));
last = max(cellfun(@(p) size(p,1),paths));
for j = 1:2
    p = paths{j};
    assert(isequal(p(times{j}+1,:),out.positions(3-j,:)) && isequal(p(end,:),m.robots(j,:)));
    steps = diff(p,1,1);
    code = 'SW.EN';
    route = code(3+steps(:,1)+2*steps(:,2));
    runs = [1 find(diff(route)~=0)+1];
    out.paths(j) = join(string(diff([runs numel(route)+1]))+string(cellstr(route(runs).')).',"");
    paths{j} = p(min(1:last,end),:);
end
same = @(a,b) any(all(a==b,2));
assert(~same(paths{1},paths{2}) && ~same(paths{1}(1:end-1,:),paths{2}(2:end,:)) && ...
    ~same(paths{2}(1:end-1,:),paths{1}(2:end,:)),'test:Stall','Shared endpoint.');
end
