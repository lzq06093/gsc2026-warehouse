function folder = compare_pallet_pilots(input,kind,indices)
%COMPARE_PALLET_PILOTS Generate independent activity records from synthetic inputs only.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
cleanup = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
raw = readlines(input,Encoding="UTF-8",EmptyLineRule="skip");
kind = string(kind);
assert(ismember(kind,["pallet" "repair"]) && isscalar(kind) && isrow(indices) && ...
    ~isempty(indices) && all(diff(indices)>0) && indices(1)>=1 && indices(end)<=numel(raw));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',kind+"-pilot-"+indices(1)+"-"+string(stamp)+"-JST");
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
fid = fopen(fullfile(folder,'observed.jsonl'),'wt','n','UTF-8');
assert(fid>=0);
done = onCleanup(@() fclose(fid));
timer = tic;
bad = 0;
for i = indices
    x = jsondecode(raw(i));
    assert(x.index==i);
    try
        if kind=="pallet"
            d = rap.palletExample(x.boxes,i);
        else
            [d,~,survey] = rap.repairExample(x.rows,x.ids);
        end
        report = struct('index',i,'label',"pilot",'result',d);
        if kind=="repair"
            report.survey = survey;
        end
    catch ex
        bad = bad+1;
        report = struct('index',i,'label',"pilot",'error',string(ex.identifier));
        fprintf('ERROR %d %s\n',i,getReport(ex,'extended','hyperlinks','off'));
    end
    fprintf(fid,'%s\n',jsonencode(report));
    if mod(i,50)<=1 || i==indices(end)
        fprintf('pilot %s %d failures=%d elapsed=%.3f\n',kind,i,bad,toc(timer));
    end
end
assert(~bad,'test:CheckPilot','%d synthetic runs failed.',bad);
end
