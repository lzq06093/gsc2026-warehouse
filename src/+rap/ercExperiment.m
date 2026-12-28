function result = ercExperiment(order,rank)
%ERCEXPERIMENT Use the same physical decks and uniform draws for all four rates.
[column,decks] = rap.pilotPlan(order);
n = 100000;
observed = zeros(0,23);
for j = 1:numel(decks)
    observed = [observed;rap.ercSample(order,rank,decks{j},j,n)];
end
synthetic = zeros(10,5);
for k = 1:10
    synthetic(k,:) = rap.ercControl(10*(rank-1)+k);
end
result = struct('column',column,'samples',n,'observed',observed,'synthetic',synthetic);
end
