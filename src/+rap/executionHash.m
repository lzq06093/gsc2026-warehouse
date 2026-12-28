function h = executionHash(matrix)
%EXECUTIONHASH Canonical integer rows for language-independent comparisons.
assert(all(isfinite(matrix) & fix(matrix)==matrix,'all'),'rap:ExecutionInput','Integer records required.');
format = [repmat('%d|',1,size(matrix,2)-1) '%d\n'];
h = rap.gate4Hash(sprintf(format,matrix.'));
end
