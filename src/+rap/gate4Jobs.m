function jobs = gate4Jobs()
%GATE4JOBS Frozen pairing order, with one checkpoint per setting.
a = compose("a%02d_",1:10);
jobs = [reshape((a.'+["fixed" "oneway" "twoway"]).',1,[]) compose("b%02d",1:20)];
end
