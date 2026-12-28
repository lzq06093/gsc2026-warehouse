function [W,wait] = jitterStep(W,i,action)
%JITTERSTEP Observe a service overrun only at the nominal completion event.
j = W.assigned(i);
a = W.jobs(j);
r = a.robot;
wait = false;
if W.jitter.padding(r)>0
    W.jitter.padding(r) = 0;
    W.resetRoutes = true;
    return
end
role = find(["Store" "Supply" "Return" "Reject"]==a.kind,1);
phase = 1+double(action=="Drop");
key = 8*(i-1)+2*(role-1)+phase;
t = W.timeS;
extra = W.jitter.pool(key);
W.jitter.service(end+1,:) = [i role phase r a.assignedS t extra key];
if extra==0
    return
end
% Never release the old surface, enter a new one or traverse an old suffix
% while the station is still holding the vehicle.
wait = true;
W.resetRoutes = true;
W.jitter.padding(r) = extra;
W.paths{r} = W.paths{r}(1:t+1,:);
if phase==1
    W.pickDue(r) = t+extra;
    W.dropDue(r) = NaN;
else
    W.dropDue(r) = t+extra;
end
W = rap.warehouseEvent(W,t+extra,action,a.boxId,"","R"+string(r));
end
