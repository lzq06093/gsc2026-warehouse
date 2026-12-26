function seconds = oversizeSeconds(distance,map)
%OVERSIZESECONDS Minimum stop-to-stop duration rounded up to a clock tick.
v = map.speedMmS;
a = map.accelMmS2;
if distance*a<=v^2
    seconds = ceil(2*sqrt(distance/a)-1e-10);
else
    seconds = ceil(distance/v+v/a-1e-10);
end
end
