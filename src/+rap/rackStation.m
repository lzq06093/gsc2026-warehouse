function s = rackStation()
%RACKSTATION Side-pick geometry in local millimetres, degrees, seconds and kg.
persistent station
if isempty(station)
    s.arm = rap.armModel("UR20");
    s.base = [0 0 1100];
    s.heading = [-90 -90 -90 -90 180 180 180 90 90 90 90];
    s.offset = [-900 -300 300 900 600 0 -600 900 300 -300 -900];
    s.face = [-90 -1950 1220;180 -1240 1240;90 -1220 1950];
    s.level = 200:500:2200;
    s.lane = [-840 -320 320 840];
    s.fixed = [-3000 -3000 -200 6000 6000 200;-125 -125 0 250 250 1100; ...
        1210 -1090 0 790 2180 700;2000 -2000 0 200 4000 3000];
    s.tool = [150 100 100;50 300 200];
    s.toolKg = 1.7;
    s.pressure = 0.03;
    s.friction = 0.5;
    s.factor = 2;
    s.load = [670 480];
    s.height = [100 430];
    s.speed = [96 96 120 168 168 168];
    s.accel = [80 80 80 160 160 160];
    s.linear = [1000 250 1200];
    s.gripS = 0.25+0.4;
    s.margin = [40 40 40 8];
    s.maxAccel = 1.8;
    s.step = 10;
    s.mode = ["low" "low" "high" "high"];
    s.side = [1 -1 1 -1];
    s.rest = [-140 -520 900;-60 -440 2250];
    s.lift = [260 -250 1550;300 -200 1600];
    station = s;
end
s = station;
end
