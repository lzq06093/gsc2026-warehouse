function W = flowState(W,i,state)
%FLOWSTATE Keep request timestamps and box recall labels synchronized.
k = W.request(i);
if ~isfield(W,'edit') || W.requests(k).stage~="dropped"
    W.boxes(i).recallState = state;
end
W.requests(k).state = state;
if state=="Completed" || state=="HandedToHuman"
    W.requests(k).endedS = W.timeS;
end
end
