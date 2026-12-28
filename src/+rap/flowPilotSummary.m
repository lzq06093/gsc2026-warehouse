function result = flowPilotSummary(stage,runs,targets,ids)
%FLOWPILOTSUMMARY Preserve missing pairs and signed differences.
if stage=="S14"
    result = struct('name',"twowayMinusFixedSealS",'available',false,'differenceS',[], ...
        'versusOnewayS',[]);
    assert(numel(runs)==3 && isequal([runs.method],["fixed" "oneway" "twoway"]) && ...
        numel(unique([runs.inputSha]))==1,'rap:PilotPair','Policy or input mismatch.');
    ok = [runs.status]=="ok";
    good = [runs(ok).metrics];
    if ~isempty(good)
        assert(numel(unique([good.layoutSha]))==1 && numel(unique([good.initial]))==1 && ...
            max([good.trueErc])-min([good.trueErc])<=1e-10,'rap:PilotPair','Initial plan differs.');
    end
    if ok(1) && ok(3)
        result.available = true;
        result.differenceS = runs(3).metrics.sealS-runs(1).metrics.sealS;
    end
    if all(ok(2:3))
        result.versusOnewayS = runs(3).metrics.sealS-runs(2).metrics.sealS;
    end
elseif stage=="S15"
    assert(isscalar(runs),'rap:PilotPair','Unexpected stress sample.');
    result = struct('name',"stress",'available',runs.status=="ok");
else
    assert(stage=="S16" && numel(runs)==22 && isequal(size(targets),[21 8]), ...
        'rap:PilotPair','Incomplete timing panel.');
    result = struct('name',"recall",'pairs',NaN(21,4));
    for k = 1:21
        q = runs(k+1);
        t = targets(k,:);
        if t(3)==0 || q.status~="ok" || runs(1).status~="ok"
            continue
        end
        m = q.metrics;
        ref = runs(1).metrics;
        owner = str2double(extractBetween(ids(t(3)),2,3));
        rest = (1:numel(m.lateness))~=owner;
        if m.endedS>=t(6)
            result.pairs(k,1) = m.endedS-t(6);
        end
        result.pairs(k,2:4) = [m.moves-ref.moves sum(m.lateness(rest)-ref.lateness(rest)) ...
            m.pallets-ref.pallets];
    end
end
end
