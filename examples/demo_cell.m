function report = demo_cell()
%DEMO_CELL Build a Simulink workcell and run synthetic motion A once.
% No inputs. Return the model path, sample count and duration in seconds.
% In the desktop, calling demo_cell without an output opens the saved model.
% A conflicting open pallet_cell or a discrepant servo trace stops the run.
root = fileparts(fileparts(mfilename('fullpath')));
pathBefore = path;
restore = onCleanup(@() path(pathBefore));
addpath(fullfile(root,'src'));
[folder,x] = rap.demoFolder("cell");
home = pwd;
back = onCleanup(@() cd(home));
cd(folder);
model = rap.buildCell(char(folder));
motions = rap.cellTable(rap.recallStation(),"A");
[signals,blocks] = rap.simCell(motions,struct('folder',folder));
ref = rap.cellLoop(motions);
expected = jsondecode(fileread(fullfile(root,'tests','fixtures','cell_expected.json'),Encoding="UTF-8"));
m = rap.cellReport(motions,signals,expected(1));
assert(isequal(signals(:,[1 2 22]),ref(:,[1 2 22])) && ...
    max(abs(signals(:,10:15)-ref(:,10:15)),[],'all')<=1e-9,'demo:Trace','Servo trace differs.');
assert(m.outcome=="done" && m.grips==x.cell.grips && m.releases==x.cell.releases && ...
    m.samples==x.cell.samples && abs(m.timeS-x.cell.timeS)<=1e-9,'demo:Servo','Timing or grip mismatch.');
report = struct('model',string(model),'samples',m.samples,'timeS',m.timeS, ...
    'grips',m.grips,'releases',m.releases,'blocks',blocks.inclusive);
fprintf('Synthetic A | %d samples before termination | %.3f s | %d grip and %d release\n%s\n', ...
    m.samples,m.timeS,m.grips,m.releases,model);
clear back
if nargout==0 && usejava('desktop')
    assert(string(model)==fullfile(folder,"pallet_cell.slx") && isfile(model), ...
        'demo:Model','Only open the generated local file.');
    open(model);
end
end
