function [estimate,latest] = priorityForecast(map,t,due,n,q)
%PRIORITYFORECAST Estimate the remaining scan, placement, exchange and convey time.
a = map.armCount;
h = map.time;
estimate = t+ceil(n*(h.scanS+h.placeS)/a)+h.swapS*ceil(q/a)+h.conveyS;
latest = h.truckS*floor(due/h.truckS)-h.openS;
end
