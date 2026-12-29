function result = palletExample(boxes,index)
%PALLETEXAMPLE A small synthetic sample and a complete frozen policy comparison.
%   Inputs - Five-field synthetic carton rows and sample index.
%   Outputs - Selected method, sampling observations and budget comparison.
%   Units - mm, kg and expected moves.
%   Errors - No named project error is declared here.
order = rap.pilotBoxes(reshape(boxes,[],5),index);
[column,decks] = rap.pilotPlan(order);
sample = rap.ercSample(order,index,decks{1},1,257);
result = struct('column',column,'observed',sample,'budget',rap.budgetExperiment(order,index));
end
