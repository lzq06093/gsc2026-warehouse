function source = gate4Synthetic(input)
%GATE4SYNTHETIC Only instantiate the supplied synthetic tuning slots.
%   Inputs - Synthetic trial definition.
%   Outputs - Anonymous orders for the specified tuning slots.
%   Units - mm, kg and probability.
%   Errors - Local identifiers include test:Gate4.
s = rap.gate4Spec(string(input.name),"rehearsal");
assert(isequal(input.ranks(:),s.ranks(:)),'test:Gate4','Unexpected synthetic prefix.');
for j = 1:numel(s.ranks)
    if iscell(input.boxes)
        v = input.boxes{j};
    else
        v = squeeze(input.boxes(j,:,:));
    end
    o = rap.gate4Order(v,s.ranks(j));
    if j==1
        source = repmat(o,1,s.count);
    end
    source(s.ranks(j)) = o;
end
end
