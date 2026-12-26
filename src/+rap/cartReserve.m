function [free,tail] = cartReserve(a,free,t,tail)
%CARTRESERVE Subtract swept cells and the terminal footprint from a robot plan.
p = a.dock;
k = 1;
prior = find(a.moves(:,1)+a.moveS<=t,1,'last');
if ~isempty(prior)
    p = a.moves(prior,2:3);
    k = prior+1;
end
left = 1;
for j = k:size(a.moves,1)
    move = a.moves(j,:);
    start = move(1)-t+1;
    if start>size(free,2)
        break
    end
    if start>left
        free(a.cells(all(a.positions==p,2),:),left:start-1) = false;
    end
    left = start+a.moveS;
    free(move(4:end),max(1,start):min(left-1,end)) = false;
    p = move(2:3);
end
tail = max(tail,min(left-1,size(free,2)-1));
free(a.cells(all(a.positions==p,2),:),left:end) = false;
end
