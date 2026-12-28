function levels = stressLevels()
%STRESSLEVELS Rows: high-risk swap %, robot and rack outage seconds,
% urgent orders, closure seconds, initial charge %, and 60-second burst %.
% Columns are none, light, medium and heavy. -1 denotes permanent loss.
levels = [0 20 50 100;0 120 600 -1;0 300 900 -1;0 1 2 3; ...
    0 300 900 900;100 60 40 20;0 2 5 10];
end
