function folder = compare_stress(pathName,indices)
%COMPARE_STRESS Verify the sample design and replay a partition of the v53 panel.
%   Input is the saved 2200-row schedule and strictly increasing row numbers.
%   Output is a fresh folder containing observations indexed by panel number.
%   Time units are seconds. Invalid rosters or histories raise test:Stress errors.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
input = readlines(pathName,EmptyLineRule="skip",Encoding="UTF-8");
if nargin<2
    indices = 1:numel(input);
end
validateattributes(indices,{'double'},{'vector','nonempty','integer','positive','<=',numel(input)});
assert(isrow(indices) && all(diff(indices)>0),'test:Stress','Invalid panel interval.');
checkRoster(input);
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"stress-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(fid>=0);
closer = onCleanup(@() fclose(fid));
timer = tic;
miss = 0;
source = [];
for j = 1:numel(indices)
    k = indices(j);
    row = jsondecode(input(k));
    if string(row.family)=="large" && isempty(source)
        source = authenticatedPrefix();
    end
    try
        d = rap.stallCase(row,source);
        checkProgress(d,row.progress);
        result = struct('number',k,'data',d);
    catch ex
        miss = miss+1;
        fprintf('ERROR case=%d family=%s index=%d step=%d %s %s\n', ...
            k,row.family,row.index,row.step,ex.identifier,ex.message);
        for location = ex.stack.'
            fprintf('%s-%d ',location.name,location.line);
        end
        fprintf('\n');
        result = struct('number',k,'error',ex.identifier);
    end
    fprintf(fid,'%s\n',jsonencode(result));
    if mod(j,25)==0 || j==numel(indices) || string(row.family)=="large"
        fprintf('STRESS count=%d failed=%d seconds=%.3f\n',j,miss,toc(timer));
    end
end
assert(miss==0,'test:Stress','%d selections did not validate.',miss);
end

function checkRoster(input)
names = ["mixed" "tight" "blocked" "recall" "low" "opposed" "large"];
limits = [100000 30000 30000 20000 10000 10000 2000];
quota = [600 300 300 300 245 250 5];
top = 200;
assert(numel(input)==top+sum(quota),'test:StressSize','Incomplete panel.');
id = zeros(numel(input),3);
key = zeros(top,4);
abc = sort(names);
for j = 1:numel(input)
    a = jsondecode(input(j));
    name = string(a.family);
    family = find(names==name,1);
    assert(~isempty(family) && a.number==j && a.index==floor(a.index) && ...
        a.index>=1 && a.index<=limits(family) && a.step==floor(a.step) && ...
        a.step>=0 && a.step<=200 && a.seed==253000000+200000*(family-1)+a.index, ...
        'test:StressSeed','Invalid case identity.');
    id(j,:) = [family a.index a.step];
    if name=="large"
        first = 1+5*mod(a.index-1,10);
        assert(isequal(a.ranks(:).',first:first+4) && all(arrayfun(@(x) isempty(x.boxes),a.orders)), ...
            'test:StressPilot','Invalid pilot group.');
    end
    if j<=top
        key(j,:) = [-a.progress.quietS find(abc==name,1) a.index a.step];
    end
end
assert(isequal(key,sortrows(key)) && size(unique(id,'rows'),1)==size(id,1), ...
    'test:StressRank','Unordered or repeated selection.');
used = top;
for family = 1:numel(names)
    skip = id(id(1:top,1)==family & id(1:top,3)==0,2);
    order = rap.seededOrder(limits(family),253150000+200000*(family-1));
    order = order(~ismember(order,skip));
    chosen = id(used+(1:quota(family)),:);
    assert(all(chosen(:,1)==family) && all(chosen(:,3)==0) && ...
        isequal(chosen(:,2).',order(1:quota(family))), ...
        'test:StressDraw','Stratified panel mismatch.');
    used = used+quota(family);
end
end

function src = authenticatedPrefix()
src = repmat(rap.pilotOrder("o001"),1,50);
for rank = 2:50
    src(rank) = rap.pilotOrder(compose("o%03d",rank));
end
end

function checkProgress(d,ref)
p = d.progress;
assert(isequal([p.quietS p.startS p.endS p.movingS],[ref.quietS ref.startS ref.endS ref.movingS]) && ...
    isequal(p.flags(:),ref.flags(:)) && isequal(p.robots(:),string(ref.robots(:))) && ...
    isequal(p.belts(:),string(ref.belts(:))),'test:StressClock','Timeline or snapshot mismatch.');
assert(all(d.faultChecks) && ~any(p.flags),'test:Stress','Unresolved check or progress issue.');
end
