function jobs = ciRoster(expected,names,counts,parts,hasVerdict)
%CIROSTER Verify every input block before reordering or using a checkpoint.
%   Inputs - Full ordered names, worker name lists, counts, worker count and terminal flag.
%   Outputs - Reassembled job names after checking order and membership.
%   Units - identifiers and counts.
%   Errors - Local identifiers include rap:CiRoster.
expected = reshape(string(expected),1,[]);
if ~iscell(names) || ~isvector(names) || ~isnumeric(counts) || numel(names)~=parts || numel(counts)~=parts || ...
        any(ismissing(expected)) || any(strlength(expected)==0) || numel(unique(expected))~=numel(expected)
    error('rap:CiRoster','Missing, empty or duplicate checkpoint list.');
end
jobs = strings(size(expected));
for j = 1:parts
    [at,terminal] = rap.ciPartition(numel(expected),parts,j,hasVerdict);
    actual = reshape(string(names{j}),1,[]);
    if counts(j)~=numel(at) || ~isequal(actual,expected(at))
        error('rap:CiRoster','Partition %d has an incorrect count or checkpoint order.',j);
    end
    jobs(at) = actual;
end
jobs(terminal) = expected(terminal);
if ~isequal(jobs,expected)
    error('rap:CiRoster','Incomplete checkpoint union.');
end
end
