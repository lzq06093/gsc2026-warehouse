function ci_smoke()
%CI_SMOKE Use the extended S1 clock only for a fresh manual Linux job.
%   Inputs - None. Uses the reviewed checkout and manual runner context.
%   Outputs - One complete archive and the post-export receipt in the checkout.
%   Units - Seconds for the hosted job.
%   Errors - test:SmokeContext if run outside the reviewed job.
assert(isunix && ~ismac && strcmp(version('-release'),'2026b') && ...
    strcmp(getenv('GITHUB_ACTIONS'),'true') && strcmp(getenv('GITHUB_EVENT_NAME'),'workflow_dispatch'), ...
    'test:SmokeContext','Expected manual Linux R2026b verification.');
root = fileparts(fileparts(mfilename('fullpath')));
assert(isempty(dir(fullfile(root,'results_*_S1_*.zip'))) && ~isfolder(fullfile(root,'out','S1')), ...
    'test:SmokeContext','Expected a fresh checkout.');
old = path;
cleanup = onCleanup(@() path(old));
addpath(fullfile(root,'src'),'-begin');
receipt = fullfile(root,'out','ci','smoke-receipt.json');
assert(~isfile(receipt),'test:SmokeContext','Refuse to reuse a receipt.');
timer = tic;
[~,archive] = rap.ciSmoke(root);
seconds = toc(timer);
assert(seconds<7200,'rap:CiSmokeBudget','Post-export deadline expired.');
result = struct('commit',getenv('GITHUB_SHA'),'run',getenv('GITHUB_RUN_ID'), ...
    'archive',archive,'elapsed',seconds);
if ~isfolder(fileparts(receipt))
    mkdir(fileparts(receipt));
end
writelines(string(jsonencode(result)),receipt,Encoding="UTF-8");
end
