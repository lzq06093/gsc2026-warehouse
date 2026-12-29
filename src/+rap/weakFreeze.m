function s = weakFreeze(s,index)
%WEAKFREEZE Hold arrival times, dimensions and risk ordinals during deletion.
%   Inputs - Scenario and rank index.
%   Outputs - Scenario with timing and risk ordinals fixed.
%   Units - grid cells for positions and model seconds for times.
%   Errors - No named project error is declared here.
[in,~,plan] = rap.weakInput(s,index,false);
orders = [in.order];
boxes = [orders.boxes];
s.recalls = sortrows(s.recalls,3);
s.fixed = struct('rows',[[boxes.lengthMm].' [boxes.widthMm].' [boxes.heightMm].' ...
    [boxes.weightKg].' [in.arrivalS].'],'ranks',plan.ranks,'side',1:size(s.oversize,1));
end
