function [in,opts,plan] = flowScenario(orders,index,series)
%FLOWSCENARIO Select only from the supplied prefix and assign local aliases.
if ~isscalar(index) || ~ismember(index,1:20) || ~isscalar(series) || ...
        ~any(series==["rehearsal" "gate" "repeat"])
    error('rap:FlowGateInput','Invalid scenario number or series.');
end
m = rap.warehouseMap("islands");
t = m.time;
step = 3;
n = 60;
offset = 0;
seed = 20270000;
if series=="rehearsal"
    n = 50;
    step = 5;
elseif series=="repeat"
    offset = 60;
    seed = 20271000;
end
if numel(orders)~=n+offset
    error('rap:FlowGateInput','Unexpected source prefix.');
end
ranks = offset+1+mod(step*(index-1)+(0:4),n);
counts = arrayfun(@(o) numel(o.boxes),orders(ranks));
keep = nnz(cumsum(counts)<=400);
if ~keep
    error('rap:FlowGateInput','The first order exceeds the scene limit.');
end
stock = any(index==[1 5 6 8 12 13 15 18 20]);
K = 0;
if stock
    K = t.truckS*ceil((sum(counts(1:keep))*t.arrivalGapS+t.truckS)/t.truckS);
end
targets = ["expected" "inbound" "rack" "robot" "feed" "deck" "sealed"];
desired = strings(1,0);
if index>=3 && index<=16
    desired = repmat(targets(1+mod(index-3,7)),1,1+2*(index>=10));
elseif index>=17 && index<=18
    desired = targets(3:5);
elseif index>=19
    desired = targets(6:7);
end
plan = struct('series',series,'index',index,'stock',stock,'knownS',K, ...
    'ranks',ranks(1:keep),'removed',ranks(keep+1:end),'desired',desired,'seed',seed+10*index);
in = repmat(struct('order',struct(),'knownS',K,'arrivalS',[],'dueS',0),1,keep);
boxes = [];
for j = 1:keep
    o = orders(ranks(j));
    o.orderId = compose("O%02d",j);
    first = numel(boxes);
    for i = 1:counts(j)
        o.boxes(i).boxId = o.orderId+compose("-%03d",i);
        o.boxes(i).orderId = o.orderId;
    end
    boxes = [boxes reshape(o.boxes,1,[])];
    in(j).order = o;
    in(j).dueS = K+t.firstDueS+t.truckS*(j-1);
    at = rap.seededOrder(counts(j),plan.seed+200+j);
    in(j).arrivalS(at) = (first+(1:counts(j)))*t.arrivalGapS;
end
opts = struct('traffic',true,'twoArms',true,'robots',size(m.robots,1),'slotCount',numel(m.slots), ...
    'stops',zeros(0,3),'labels',struct('boxId',{},'problem',{}),'recalls',struct('boxId',{},'timeS',{}));
if index==17 || index==18
    permutation = rap.seededOrder(opts.robots,plan.seed+400);
    q = (1:3).';
    opts.stops = [permutation(1:3).' K+t.openS*q t.loadS*(q+1)];
elseif index>=19
    problems = ["unreadable" "mismatch"];
    for i = rap.seededOrder(numel(boxes),plan.seed+500)
        if rap.inspectBox(m,boxes(i))==""
            k = numel(opts.labels);
            opts.labels(k+1) = struct('boxId',boxes(i).boxId,'problem',problems(1+mod(k,2)));
            if k==3
                break
            end
        end
    end
end
end
