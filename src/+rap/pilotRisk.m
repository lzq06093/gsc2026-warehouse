function [boxes,pairs] = pilotRisk(boxes,pct,seed,order)
%PILOTRISK Exchange labels in disjoint high/low pairs, keeping probability mass.
high = find([boxes.isHighRisk]);
low = find(~[boxes.isHighRisk]);
number = floor((pct*numel(high)+50)/100);
pairs = zeros(number,2);
if number==0
    return
end
assert(number<=numel(low),'rap:FlowPilot','Not enough low-risk boxes.');
a = rap.seededOrder(numel(high),seed+30+order);
b = rap.seededOrder(numel(low),seed+40+order);
for k = 1:number
    i = high(a(k));
    j = low(b(k));
    pairs(k,:) = [i j];
    boxes(i).isHighRisk = false;
    boxes(j).isHighRisk = true;
    temp = boxes(i).recallProbability;
    boxes(i).recallProbability = boxes(j).recallProbability;
    boxes(j).recallProbability = temp;
end
end
