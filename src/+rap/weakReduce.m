function [s,path,last,attempts] = weakReduce(s,test)
%WEAKREDUCE First matching deletion to a fixed point, including the last full pass.
%   Inputs - Initial scenario and failure predicate.
%   Outputs - Reduced scenario, accepted path, last pass and attempt count.
%   Units - indices and counts.
%   Errors - Local identifiers include rap:WeakReduction.
path = zeros(1,0);
attempts = 0;
assert(test(s),'rap:WeakReduction','The source does not reproduce.');
while true
    list = rap.weakChildren(s);
    last = numel(list);
    found = false;
    for i = 1:last
        attempts = attempts+1;
        if test(list{i})
            path(end+1) = i;
            s = list{i};
            found = true;
            break
        end
    end
    if ~found
        break
    end
end
end
