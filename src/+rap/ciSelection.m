function chosen = ciSelection(req)
%CISELECTION Verify the external roster and derive the local worker independently.
%   Inputs - Verification request with expected names, worker position and preload count.
%   Outputs - Ordered jobs for the worker or join.
%   Units - one-based workers, zero denotes a join.
%   Errors - Local identifiers include rap:CiSelection.
roster = reshape(string(req.all),1,[]);
chosen = reshape(string(req.selected),1,[]);
stage = string(req.stage);
allowed = ["S2" "S4" "S5" "S6" "S7" "S8" "S9" "S10" "S11" "S12" "S13" "S14" "S15" "S16" "S17" "S18"];
assert(isscalar(stage) && ismember(stage,allowed) && islogical(req.hasVerdict) && ...
    isequal(req.hasVerdict,ismember(stage,["S9" "S10"])) && ~any(ismissing(roster)) && ...
    numel(unique(roster))==numel(roster) && ~isempty(roster),'rap:CiSelection','Invalid stage roster.');
if req.hasVerdict
    assert(roster(end)=="gate",'rap:CiSelection','Expected a final verdict.');
end
n = numel(roster);
rap.ciPartition(n,req.parts,1,req.hasVerdict);
if req.part==0
    assert(req.parts>1 && req.preloaded==n-double(req.hasVerdict),'rap:CiSelection','Join is incomplete.');
    pieces = cell(1,req.parts);
    for j = 1:req.parts
        idx = rap.ciPartition(n,req.parts,j,req.hasVerdict);
        pieces{j} = roster(idx);
    end
    want = rap.ciRoster(roster,pieces,cellfun(@numel,pieces),req.parts,req.hasVerdict);
else
    assert(req.preloaded==0,'rap:CiSelection','Unexpected reused checkpoints.');
    want = roster(rap.ciPartition(n,req.parts,req.part,req.hasVerdict));
end
assert(isequal(chosen,want),'rap:CiSelection','Missing, changed or reordered jobs.');
end
