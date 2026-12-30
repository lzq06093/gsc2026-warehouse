function [result,L,survey] = repairExample(rows,requests,includeAmple)
%REPAIREXAMPLE A complete synthetic one-deck comparison.
%   Inputs - Placement rows, requests and an optional logical ample-storage flag.
%   Outputs - Repair comparisons, starting ledger and optional removal survey.
%   Units - mm, kg, degrees and seconds.
%   Errors - No named project error is declared here.
if nargin<3
    includeAmple = false;
end
rows = reshape(rows,[],8);
n = size(rows,1);
turn = rows(:,8)==90;
dims = rows(:,4:6);
dims(turn,1:2) = dims(turn,[2 1]);
order = rap.pilotBoxes([dims rows(:,7) ones(n,1)],1);
deck = [(1:n).' rows(:,1:6) rows(:,8)];
L = rap.repairLedger(order,deck,requests);
if nargout>2
    survey = rap.removalSurvey(order,{deck});
end
result = rap.repairPlans(L,includeAmple);
end
