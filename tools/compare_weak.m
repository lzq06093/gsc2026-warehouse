function path = compare_weak(inputs,indices)
%COMPARE_WEAK Separate auxiliary cases. No E6 discovery panel is called.
if nargin<2
    indices = 1:1000;
end
root = fileparts(fileparts(mfilename('fullpath')));
stamp = char(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
path = fullfile(root,'out',sprintf('weak-%04d-%s-JST',indices(1),stamp));
assert(~isfolder(path));
mkdir(path);
fprintf('Output: %s\n',path);
f = fopen(fullfile(path,'observed.jsonl'),'wb');
assert(f>=0);
guard = onCleanup(@()fclose(f));
timer = tic;
for i = indices
    s = rap.readScenario(fullfile(inputs,compose("m%04d.json",i)));
    x = rap.weakCase(s,i);
    item = struct('attempt',i,'valid',true,'rejection',"",'outcome',x);
    fprintf(f,'%s\n',jsonencode(item));
    if x.grade.level>=3
        fprintf('Review auxiliary %d %s\n',i,x.grade.key);
    end
    if mod(find(i==indices,1),50)==0
        fprintf('Auxiliary %d elapsed %.3f\n',i,toc(timer));
    end
end
fprintf('Auxiliary count %d elapsed %.3f\n',numel(indices),toc(timer));
end
