function folder = compare_ready(inputs,indices)
%COMPARE_READY Check the paired warehouse controls and six hosted timelines per warehouse.
%   Inputs - Directory of synthetic controls and unique scenario numbers.
%   Outputs - A private folder with observed.jsonl and clock.csv.
%   Units - Seconds for seven probe costs and the export delay.
%   Errors - test:ClockFile if a new comparison file cannot be written.
if nargin<2
    indices = 1:1000;
end
folder = compare_ci(inputs,indices);
home = fileparts(fileparts(mfilename('fullpath')));
prior = path;
cleanup = onCleanup(@()path(prior));
addpath(fullfile(home,'src'));
[s,within] = rap.ciSmokeStage();
f = fopen(fullfile(folder,'clock.csv'),'wb');
assert(f>0,'test:ClockFile','Cannot write clock observations.');
file = onCleanup(@()fclose(f));
fprintf(f,'scenario,trial,attempted,beforeExport,afterExport,complete\n');
for i = reshape(indices,1,[])
    sample = rap.seededOrder(31,2027660000+i);
    baseline = [sample(1:5) 760+sample(6) sample(7)];
    trials = [baseline;2*baseline;6*baseline;repmat(baseline,3,1)];
    trials(4,6) = 7078+mod(sample(8),5)-sum(baseline(1:5));
    trials(5:6,6) = 7079-sum(baseline(1:5));
    trials(5,7) = 119+mod(sample(9),5);
    trials(6,7) = 119;
    delay = [sample(11:13) 1 0 mod(sample(10),3)];
    for k = 1:size(trials,1)
        elapsed = 0;
        attempted = 0;
        for j = 1:numel(s.jobs)
            if ~rap.stageBudget(0,elapsed,s)
                break
            end
            elapsed = elapsed+trials(k,j);
            attempted = attempted+1;
        end
        after = elapsed+delay(k);
        left = numel(s.jobs)-attempted;
        passed = within(elapsed,after,left) && left==0;
        fprintf(f,'%d,%d,%d,%d,%d,%d\n',i,k,attempted,elapsed,after,passed);
    end
end
fprintf('Hosted clocks checked: %d.\n',6*numel(indices));
end
