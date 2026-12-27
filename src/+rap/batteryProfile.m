function [level,home,retire,failed] = batteryProfile(m,paths)
%BATTERYPROFILE Independent per-second reconstruction from immutable inputs.
cfg = m.battery;
last = size(paths{1},1)-1;
n = numel(paths);
retire = Inf(1,n);
failed = false(last,n);
for stop = cfg.stops.'
    failed(stop(2)+1:min(last,stop(2)+stop(3)),stop(1)) = true;
end
if isfield(m,'outages')
    for incident = m.outages
        if ~startsWith(incident.unit,"R")
            continue
        end
        j = str2double(extractAfter(incident.unit,"R"));
        from = incident.startS;
        duration = min(incident.lengthS,m.time.rescueS);
        if incident.lengthS>m.time.rescueS
            retire(j) = min(retire(j),from+duration);
        end
        failed(from+1:min(last,from+duration),j) = true;
    end
end
level = zeros(last+1,n);
home = false(last+1,n);
level(1,:) = cfg.start;
% Compute each station's residence runs from the final tracks. No forecasts.
for j = 1:n
    home(:,j) = all(paths{j}==m.robots(j,:),2);
    charge = home(1:last,j) & home(2:end,j) & ~failed(:,j);
    until = min(last,retire(j));
    v = cfg.start(j);
    for k = 1:until
        if charge(k)
            v = min(cfg.capacity,v+cfg.rate);
        else
            v = v-1;
        end
        level(k+1,j) = v;
    end
    level(until+2:end,j) = v;
end
end
