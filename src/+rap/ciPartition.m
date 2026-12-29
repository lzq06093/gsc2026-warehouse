function [indices,terminal] = ciPartition(count,parts,part,hasVerdict)
%CIPARTITION Allocate checkpoints without distributing a dependent verdict.
%   Inputs - Workload size, worker count, worker index and dependent-verdict flag.
%   Outputs - Ordered checkpoint indices and any deferred final index.
%   Units - positive counts and one-based indices.
%   Errors - Local identifiers include rap:CiPartition.
if ~whole(count) || ~whole(parts) || ~whole(part) || ~islogical(hasVerdict) || ~isscalar(hasVerdict) || ...
        count<1 || parts<1 || parts>256 || part<1 || part>parts || double(parts)>double(count)-double(hasVerdict)
    error('rap:CiPartition','Invalid workload, partition count or worker index.');
end
count = double(count);
parts = double(parts);
part = double(part);
terminal = [];
if parts==1
    indices = 1:count;
else
    last = count-double(hasVerdict);
    indices = part:parts:last;
    if hasVerdict
        terminal = count;
    end
end
end

function yes = whole(v)
yes = isscalar(v) && isnumeric(v) && isreal(v) && isfinite(v) && v==fix(v) && v<=1000000;
end
