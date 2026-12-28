function [ticks,area] = vehicleProfile(distance,vmax,delta,cap,limited,hz)
%VEHICLEPROFILE Shortest integer sample horizon for a bounded rest-to-rest leg.
% Velocity knots in mm/s. Zero endpoints make the area an integer.
required = round(distance*1000)*hz;
lo = max(1,floor(required/vmax));
hi = max(lo+1,ceil(required/cap)+2*ceil(vmax/delta)+1);
while hi-lo>1
    n = floor((lo+hi)/2);
    if integral(n,vmax,delta,cap,limited)>=required
        hi = n;
    else
        lo = n;
    end
end
ticks = hi;
area = integral(hi,vmax,delta,cap,limited);
end

function area = integral(n,top,delta,cap,slow)
area = 0;
for t = 1:n-1
    s = min(top,delta*min(t,n-t));
    if slow>0
        s = min(s,cap+delta*max(0,t-slow));
    end
    area = area+s;
end
end
