function [result,L] = repairExample(rows,requests)
%REPAIREXAMPLE A complete synthetic one-deck comparison.
rows = reshape(rows,[],8);
n = size(rows,1);
turn = rows(:,8)==90;
dims = rows(:,4:6);
dims(turn,1:2) = dims(turn,[2 1]);
order = rap.pilotBoxes([dims rows(:,7) ones(n,1)],1);
L = rap.repairLedger(order,[(1:n).' rows(:,1:6) rows(:,8)],requests);
result = rap.repairPlans(L);
end
