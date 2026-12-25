function p = cellTiming()
%CELLTIMING Project design decisions in degrees, millimeters and seconds.
p.stepS = 0.002;
p.jointSpeed = 60;
p.jointAccel = 80;
p.lineSpeed = 250;
p.lineAccel = 1200;
p.speedLimit = [120 120 150 210 210 210];
p.gripS = 0.25;
p.releaseS = 0.4;
p.gripLimitS = 1.0;
p.brakeS = 0.75;
p.gain = 25;
p.lagS = 0.01;
p.settleDeg = 0.02;
p.settleSpeed = 0.1;
end
