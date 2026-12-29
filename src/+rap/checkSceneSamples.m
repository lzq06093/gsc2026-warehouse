function n = checkSceneSamples(W,name,lines)
%CHECKSCENESAMPLES Compare the full canonical projection, including singleton rows.
%   Inputs - Finished warehouse, case identifier and serialized sample lines.
%   Outputs - Number of matching frames after comparison.
%   Units - count and model seconds.
%   Errors - Local identifiers include test:Scene.
header = jsondecode(lines(1));
times = reshape(header{2},1,[]);
assert(string(header{1})==name && numel(lines)==1+numel(times),'test:Scene','Wrong scene input.');
frames = rap.warehouseScene(W,times);
for j = 1:numel(frames)
    assert(sum(frames(j).counts)==numel(W.ids),'test:Scene','Inventory changed.');
    actual = rap.sceneLine(frames(j));
    if actual~=lines(1+j)
        expected = jsondecode(lines(1+j));
        observed = jsondecode(actual);
        for key = string(fieldnames(expected)).'
            assert(isequaln(expected.(key),observed.(key)),'test:Scene', ...
                'Different %s at %d in %s.',key,times(j),name);
        end
        error('test:Scene','Serialization mismatch at %d in %s.',times(j),name);
    end
end
n = numel(frames);
end
