function [at,proof,labels] = gate4Window(W,b,seed)
%GATE4WINDOW Use a plain completed history to identify a physical interval.
labels = strings(1,0);
if b==19
    e = W.log([W.log.kind]=="Scan" & [W.log.outcome]=="stack");
    assert(numel(e)>=2,'rap:Gate4Input','Insufficient ordinary scans.');
    at = e(1).timeS;
    pool = e([e.timeS]<=at+3*W.map.time.loadS);
    assert(numel(pool)>=2,'rap:Gate4Input','Missing scan cluster.');
    pick = rap.seededOrder(numel(pool),seed+17);
    labels = [pool(pick(1:2)).boxId];
    proof = join(["witness" string(at) labels],"|");
    return
end
if b==2
    work = W.jobs([W.jobs.droppedS]-[W.jobs.pickedS]>=4);
    parcel = [work.boxId];
    starts = [work.pickedS];
    ends = [work.droppedS];
    unit = "R"+string([work.robot]);
else
    assert(b==5);
    placements = W.log([W.log.kind]=="Place" & [W.log.robotId]=="A2");
    [~,first] = unique(string({placements.palletId}),'stable');
    placements(first) = [];
    parcel = string({placements.boxId});
    ends = [placements.timeS];
    starts = ends-W.map.time.placeS;
    unit = string({placements.robotId});
end
assert(~isempty(parcel),'rap:Gate4Input','Missing occupied interval.');
[~,idx] = sort(parcel);
draw = rap.seededOrder(numel(idx),seed+17);
p = idx(draw(1));
at = floor((starts(p)+ends(p))/2);
proof = join(["witness" string(at) unit(p) parcel(p) ...
    string([starts(p) ends(p) draw(1) numel(idx)])],"|");
end
