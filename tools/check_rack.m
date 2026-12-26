function [folder,report] = check_rack()
%CHECK_RACK Full synthetic station sweep, outside S1.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"rack-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
timer = tic;
report = rap.auditRack(100:30:430);
report.seconds = toc(timer);
report.startedJST = string(stamp);
report.endedJST = string(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
file = fopen(fullfile(folder,'summary.json'),'wt','n','UTF-8');
assert(file>=0);
finish = onCleanup(@() fclose(file));
fprintf(file,'%s\n',jsonencode(report));
fprintf('%s\n',jsonencode(report));
clear finish
assert(report.paths==1704 && report.changes==3 && report.accepted && ...
    report.maxMoveS>41 && max(report.maxMoveS,report.maxPassS)<=42);
end
