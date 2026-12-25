function s = recallStation()
%RECALLSTATION Synthetic pallet-frame geometry, masses and nominal margins.
s.arm = rap.armModel("UR20");
s.baseMm = [600 -450 1200];
s.toolMm = [100 100 250];
s.toolMassKg = 1.7;
s.linkMarginMm = 50;
s.heldMarginMm = 20;
s.liftMm = 50;
s.bufferOriginMm = [0 -1700 0
    -1300 -850 0];
s.returnCenterMm = [1500 -450 0];
s.fixedMm = [0 0 -150 1200 800 150
    0 -1700 -150 1200 800 150
    -1300 -850 -150 1200 800 150
    1100 -850 -150 800 800 150
    475 -575 -150 250 250 1350
    -1500 -3000 -250 4500 5000 100];
s.homeDeg = rap.armPosture(s,[1300 -450 1800],0);
end
