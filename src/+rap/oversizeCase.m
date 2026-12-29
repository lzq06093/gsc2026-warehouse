function [result,items] = oversizeCase(control)
%OVERSIZECASE Decode portable synthetic controls. No external orders.
%   Inputs - Portable numeric control.
%   Outputs - Synthetic side-aisle history and scripted items.
%   Units - mm, kg and model seconds.
%   Errors - Local identifiers include test:AisleClock, test:AisleItems, test:AisleLegs,
%   test:AisleLog.
items = reshape(control.input,1,[]);
if isempty(items)
    m = rap.oversizeMap();
    items = repmat(cell2struct(cell(1,numel(m.fields)),cellstr(m.fields),2),1,0);
end
for k = 1:numel(items)
    if isempty(items(k).recallS)
        items(k).recallS = NaN;
    end
end
result = rap.runOversize(items);
expected = control.expected;
assert(isequal(result.log,reshape(expected.log,[],5)),'test:AisleLog','Case %d event mismatch.',control.index);
assert(isequal(result.summary,reshape(expected.items,[],6)),'test:AisleItems','Case %d inventory mismatch.',control.index);
legs = reshape(expected.legs,[],10);
assert(isequal(size(legs),size(result.legs)) && all(abs(legs-result.legs)<1e-7,'all'), ...
    'test:AisleLegs','Case %d trajectory mismatch.',control.index);
assert(result.endS==expected.endS && result.busyS==expected.busyS,'test:AisleClock','Case %d clock.',control.index);
end
