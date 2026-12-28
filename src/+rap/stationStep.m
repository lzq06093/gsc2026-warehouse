function S = stationStep(c)
%STATIONSTEP One clock per stationary resource with acknowledged completion.
S = c(:,1:18);
for j = 1:size(c,1)
    t = S(j,18);
    if c(j,32)>0
        S(j,2:5) = [c(j,32) t c(j,34) c(j,33)];
    end
    t = t+1;
    if S(j,2)>0 && t-S(j,3)==S(j,4)
        S(j,1) = S(j,2);
        S(j,2) = 0;
    end
    S(j,18) = t;
end
end
