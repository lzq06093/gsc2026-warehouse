function orders = finalOrders(count,permit)
%FINALORDERS The only reader of the reserved group. No pilot calls this function.
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
file = fullfile(root,'config','final_run.json');
try
    if nargin~=2 || ~isfile(file) || ~strcmp(char(java.io.File(file).getCanonicalPath()),file)
        error('rap:FinalLocked','Approval unavailable.');
    end
    text = fileread(file,Encoding="UTF-8");
    fields = regexp(text,'"([A-Za-z]+)"\s*:','tokens');
    assert(numel(fields)==4 && ~contains(text,"\"));
    approval = jsondecode(text);
    today = datetime('now','TimeZone','Asia/Tokyo','Format','yyyy-MM-dd');
    rap.assertFinalPermit(approval,count,permit,revision(root),string(today));
catch
    error('rap:FinalLocked','No matching approval for the current checkout, date, experiment and count.');
end
source = fullfile(root,'data','raw','bed-bpp_v1.json');
data = rap.loadBedBpp(source,78279099);
groups = rap.splitOrders(data);
selected = groups.final;
for k = 1:count
    orders(k) = rap.makeOrder(data,selected.orderId(k),selected.shuffledIndex(k),0.03);
end
end

function id = revision(root)
% No external commands. A detached HEAD or a local branch must resolve.
repo = fullfile(root,'.git');
id = strip(string(fileread(fullfile(repo,'HEAD'))));
if startsWith(id,"ref: ")
    ref = extractAfter(id,5);
    assert(~isempty(regexp(ref,'^refs/heads/[A-Za-z0-9_./-]+$','once')) && ~contains(ref,".."));
    file = fullfile(repo,ref);
    if isfile(file)
        id = strip(string(fileread(file)));
    else
        lines = readlines(fullfile(repo,'packed-refs'));
        id = extractBefore(lines(endsWith(lines," "+ref)),41);
    end
end
end
