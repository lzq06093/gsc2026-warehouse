function folder = compare_gate4(input,indices,purpose)
%COMPARE_GATE4 Compare independent schedules, including the repeated A runs.
if nargin<3
    purpose = "rehearsal";
end
purpose = string(purpose);
assert(isscalar(purpose) && ismember(purpose,["rehearsal" "practice"]));
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if isfolder(input)
    source = rap.tuningOrders(50);
    names = rap.gate4Jobs();
else
    rows = readlines(input,Encoding="UTF-8",EmptyLineRule="skip");
    names = strings(1,numel(rows));
end
if nargin<2
    indices = 1:numel(names);
end
assert(isrow(indices) && ~isempty(indices) && all(diff(indices)>0) && indices(end)<=numel(names));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"gate4-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(fid>=0);
finish = onCleanup(@() fclose(fid));
start = tic;
miss = 0;
series = rap.gate4Jobs();
fullGroups = ~isfolder(input) && all(diff(indices)==1) && mod(indices(1)-1,numel(series))==0 && ...
    mod(numel(indices),numel(series))==0;
for k = indices
    timer = tic;
    if isfolder(input)
        name = names(k);
        control = jsondecode(fileread(fullfile(input,name+".json"),Encoding="UTF-8"));
    else
        data = jsondecode(rows(k));
        assert(data.number==k);
        name = string(data.name);
        control = data.reference;
        source = rap.gate4Synthetic(data);
    end
    try
        [row,w] = rap.gate4Case(name,source,purpose,control);
        if ~row.matched || ~row.equal
            miss = miss+1;
            fprintf('MISMATCH %d %s %s repeat=%d\n',k,name,row.difference,row.equal);
        end
        if ~isempty(row.data.checks.traffic) || ~isempty(row.data.checks.island) || ~isempty(row.data.checks.issues)
            disp(row.data.checks);
        end
        result = struct('number',k,'row',row,'seconds',toc(timer));
        if fullGroups
            slot = mod(k-1,numel(series))+1;
            group(slot) = row;
            if slot==numel(series)
                result.group = rap.gate4Verdict(group);
            end
        end
    catch ex
        miss = miss+1;
        fprintf('ERROR %d %s %s %s\n',k,name,ex.identifier,ex.message);
        for pos = ex.stack.'
            fprintf('%s-%d ',pos.name,pos.line);
        end
        fprintf('\n');
        result = struct('number',k,'error',ex.identifier);
    end
    fprintf(fid,'%s\n',jsonencode(result));
    if isfolder(input) || mod(k,20)<=1 || k==indices(end)
        fprintf('G4 %d %s failed=%d seconds=%.3f total=%.3f\n',k,name,miss,toc(timer),toc(start));
    end
end
assert(miss==0,'test:Gate4','%d unmatched cases.',miss);
end
