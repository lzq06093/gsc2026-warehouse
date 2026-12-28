function group = pilotStratum(density)
%PILOTSTRATUM Order statistics 17 and 34 of mean tuning B0 fill.
edges = [0.42781458333333333 0.4507847222222222];
group = 1+sum(density>edges);
end
