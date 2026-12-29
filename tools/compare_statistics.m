function folder = compare_statistics(inputs,indices)
%COMPARE_STATISTICS Run the synthetic coverage study or paired warehouse trials.
root = fileparts(fileparts(mfilename('fullpath')));
original = path;
restore = onCleanup(@()path(original));
addpath(fullfile(root,'src'));
stamp = char(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
kind = 'coverage';
if nargin>0
    assert(nargin==2 && isnumeric(indices) && isvector(indices) && ~isempty(indices) && ...
        all(ismember(indices,1:1000)) && numel(unique(indices))==numel(indices),'rap:ComparisonIds','Use distinct case numbers.');
    indices = reshape(indices,1,[]);
    kind = sprintf('paired-%04d-%04d',indices(1),indices(end));
end
folder = fullfile(root,'out',['statistics-' kind '-' stamp '-JST']);
rap.claimAnalysisOutput(folder);
fprintf('Output: %s\n',folder);
t = tic;
if nargin==0
    plan = rap.analysisPlan();
    f = fopen(fullfile(folder,'coverage.csv'),'wb');
    assert(f>=0);
    close = onCleanup(@()fclose(f));
    fprintf(f,['shape,n,trial,sampleSeed,bootstrapSeed,upper,truth,mean,median,better,worse,tied,worst,' ...
        'acceleration,bias,usable,constant,percentileLo,percentileHi,bcaLo,bcaHi,studentizedLo,studentizedHi\n']);
    for h = 1:numel(plan.study.shapes)
        for j = 1:numel(plan.study.sizes)
            for i = 1:plan.study.trials
                x = rap.intervalCase(h,j,i);
                fprintf(f,'%s',plan.study.shapes(h).name);
                fprintf(f,',%.17g',x);
                fprintf(f,'\n');
            end
            fprintf('Study %s n=%d samples=%d elapsed %.3f\n',plan.study.shapes(h).name, ...
                plan.study.sizes(j),i,toc(t));
        end
    end
    return
end
f = fopen(fullfile(folder,'paired.jsonl'),'wb');
assert(f>=0);
close = onCleanup(@()fclose(f));
for i = indices
    s = rap.readScenario(fullfile(inputs,compose("m%04d.json",i)));
    record = rap.weakCase(s,i);
    a = spans(record.challenge.data);
    b = spans(record.baseline.data);
    summary = rap.pairedSummary(a,b,2027509000+i);
    item = struct('attempt',i,'valid',true,'rejection',"",'outcome',record,'a',a,'b',b,'summary',summary);
    fprintf(f,'%s\n',jsonencode(item));
    if mod(find(indices==i,1),50)==0
        fprintf('Pair %d elapsed %.3f\n',i,toc(t));
    end
end
fprintf('Warehouses %d, elapsed %.3f\n',numel(indices),toc(t));
end

function values = spans(d)
a = split(d.events(:),"|",2);
values = zeros(size(d.ids));
for i = 1:numel(d.ids)
    hit = find(a(:,5)==d.ids(i),1,'last');
    values(i) = str2double(a(hit,2))-d.arrivals(i);
end
end
