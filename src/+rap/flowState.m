function W = flowState(W,i,state)
%FLOWSTATE Keep request timestamps and box recall labels synchronized.
k = W.request(i);
W.boxes(i).recallState = state;
W.requests(k).state = state;
if state=="Completed" || state=="HandedToHuman"
    W.requests(k).endedS = W.timeS;
end
end
