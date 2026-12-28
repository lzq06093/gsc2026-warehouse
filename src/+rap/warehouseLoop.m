function [history,seconds] = warehouseLoop(z)
%WAREHOUSELOOP Independent clock host for the exact same sampled transitions.
timer = tic;
R = z.timing.robots;
S = z.initial;
p = z.parameters;
row = rap.warehouseSample(S,R);
history = zeros(min(100000,z.maxTick+1),numel(row));
history(1,:) = row;
for k = 1:z.maxTick
    command = rap.warehousePermit(z.book,S,p);
    for r = 1:R
        S(r,:) = rap.vehicleStep(command(r,:));
    end
    S(R+1:end,:) = rap.stationStep(command(R+1:end,:));
    if k+1>size(history,1)
        history(min(z.maxTick+1,k+100000),1) = 0;
    end
    history(k+1,:) = rap.warehouseSample(S,R);
    if all(S(:,1)==p(:,1))
        history = history(1:k+1,:);
        seconds = toc(timer);
        return
    end
end
error('rap:ExecutionTimeout','The sample horizon was exhausted.');
end
