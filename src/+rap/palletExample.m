function result = palletExample(boxes,index)
%PALLETEXAMPLE A small synthetic sample and a complete frozen policy comparison.
order = rap.pilotBoxes(reshape(boxes,[],5),index);
[column,decks] = rap.pilotPlan(order);
sample = rap.ercSample(order,index,decks{1},1,257);
result = struct('column',column,'observed',sample,'budget',rap.budgetExperiment(order,index));
end
