function m = oversizeMap()
%OVERSIZEMAP Separate fenced side aisle. All distance fields use mm.
m.name = "MiR1350";
m.source = "https://mobile-industrial-robots.com/products/robots/mir1350/specifications";
m.sourceDate = "2026-12-26";
m.vehicleMm = [1350 910 322];
m.payloadKg = 1350;
m.maxSpeedMmS = 1200;
m.nominalAisleMm = 1800;
m.batteryMin = 405;
m.speedMmS = 1000;
m.accelMmS2 = 300;
m.boundsMm = [23000 26000 0 17000];
m.xMm = mean(m.boundsMm(1:2));
m.bayXmm = 27500;
m.itemLimit = [2000 1200 2200 0.8*m.payloadKg];
m.places = ["O-IN" "O-"+string(1:6) "O-RET" "O-OUT"];
m.yMm = [1000 3000:2000:13000 15000 16500];
m.capacity = [2 ones(1,6) Inf 2];
m.in = 1;
m.bays = 2:7;
m.ret = 8;
m.out = 9;
m.truck = 10;
m.sent = 11;
m.human = 12;
m.cart = 13;
% The last dock label is beyond the safe center for a 2 m cargo envelope.
m.centerMm = min(m.yMm,m.boundsMm(4)-m.itemLimit(1)/2);
floor = rap.warehouseMap("islands");
m.wallMm = floor.width*floor.cellMm;
m.time = floor.time;
m.time.pickS = 30;
m.time.dropS = 30;
m.fields = ["itemId" "orderId" "lengthMm" "widthMm" "heightMm" "weightKg" ...
    "arrivalS" "dueS" "knownS" "recallS"];
m.events = ["Request" "Late" "Arrival" "Reject" "Admit" "Assign" "StartPick" "Pick" ...
    "Redirect" "Brake" "Resume" "StartDrop" "Drop" "Home" "Park" "Book" "Load" "Depart"];
end
