function folder = compare_capacity(group,indices)
%COMPARE_CAPACITY Retain one isolated history per matched pilot or synthetic trial.
root = fileparts(fileparts(mfilename('fullpath')));
prior = path;
restore = onCleanup(@() path(prior));
addpath(fullfile(root,'src'));
if ischar(group) && isrow(group)
    group = string(group);
end
assert(isa(indices,'double') && isrow(indices) && ~isempty(indices) && ...
    all(indices==fix(indices)) && all(diff(indices)>0),'rap:Capacity','Use increasing case indices.');
rap.capacityDesign(group,indices(1));
rap.capacityDesign(group,indices(end));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"capacity-"+group+"-"+string(indices(1))+"-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
timer = tic;
errors = 0;
stalls = 0;
for j = 1:numel(indices)
    i = indices(j);
    try
        row = rap.capacityTrial(group,i);
    catch ex
        row = struct('spec',rap.capacityDesign(group,i),'status',"error",'reason',string(ex.identifier));
        fprintf(2,'Failure %d %s\n',i,getReport(ex,'extended','hyperlinks','off'));
    end
    errors = errors+ismember(row.status,["invalid" "error"]);
    stalls = stalls+(row.status=="stalled");
    saveText(fullfile(folder,compose("%04d.json",i)),jsonencode(row));
    if j==1 || mod(j,10)==0 || j==numel(indices)
        fprintf('pilot %s index=%d trials=%d errors=%d stalled=%d elapsed=%.3f\n', ...
            group,i,j,errors,stalls,toc(timer));
    end
end
assert(errors==0,'rap:Capacity','Invalid or failed trials are retained.');
end

function saveText(name,text)
tmp = name+".part";
assert(~isfile(tmp) && ~isfile(name),'rap:Capacity','Existing trial.');
id = fopen(tmp,'wb');
assert(id>=0);
guard = onCleanup(@() fclose(id));
raw = unicode2native(char(text),'UTF-8');
assert(fwrite(id,raw,'uint8')==numel(raw));
clear guard
assert(movefile(tmp,name));
end
