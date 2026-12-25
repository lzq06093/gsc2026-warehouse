function record = probeS8(name,folder)
%PROBES8 No real order is opened until all five controls match.
timer = tic;
spec = rap.stageS8();
which = find(spec.jobs == name,1);
assert(~isempty(which),'rap:UnknownProbe','Unknown cell job.');
s = rap.recallStation();
opts = struct('folder',fullfile(folder,'model'));
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
cases = jsondecode(fileread(fullfile(root,'tests','fixtures','cell_expected.json'),Encoding="UTF-8"));
if which <= 5
    e = cases(which);
    opts.stopSamples = e.stopSamples;
    opts.failRow = e.failRow;
    T = rap.cellTable(s,string(e.recall));
    scenario = struct('index',which,'label',string(e.name));
    moves = nnz(T.data(:,16) == 1);
    added = T.added;
else
    controls = rap.checkpointRows(folder,spec.name,spec.jobs(1:5));
    for j = 1:5
        previous = controls(j);
        assert(previous.matched && previous.scenario.label == string(cases(j).name) && ...
            previous.report.samples == cases(j).samples && ...
            isequaln(previous.report.rowEnds,cases(j).rowEnds(:).'), ...
            'rap:CellPreflight','A control is missing or inconsistent.');
    end
    [scenario,L] = rap.recallScenario(rap.gateOrders(200),which-5);
    [~,steps] = rap.runRecall(s,L);
    assert(steps(end).kind == "Close",'rap:CellPlan','The v25 sequence did not close.');
    T = rap.cellTable(s,steps);
    moves = nnz(~ismissing([steps.boxId]));
    added = nnz([steps.kind] == "NewPallet");
end
t = tic;
[observed,blocks] = rap.simCell(T,opts);
simSeconds = toc(t);
t = tic;
plain = rap.cellLoop(T,opts);
loopSeconds = toc(t);
assert(isequal(size(plain),size(observed)) && isequal(plain(:,[1 2 22 23]),observed(:,[1 2 22 23])), ...
    'rap:CellWiring','Sample count or discrete signals differ.');
jointError = max(abs(observed(:,10:15)-plain(:,10:15)),[],'all');
assert(jointError <= 1e-9 && max(abs(plain-observed),[],'all') <= 1e-9, ...
    'rap:CellWiring','Servo or command trace differs.');
trace = [];
if which <= 5
    r = rap.cellReport(T,observed,e);
    trace = [e.trace(:,1) observed(e.trace(:,1)+1,[1 2 22 10:15])];
    matched = true;
else
    r = rap.cellReport(T,observed);
    p = rap.cellTiming();
    matched = r.outcome == "done" && r.grips == moves && r.releases == moves && ...
        max(abs(r.finalDeg-T.data(end,7:12))) <= p.settleDeg && ...
        r.toolMm <= 1 && r.lateralMm <= 0.5 && r.speedRatio < 1;
end
details = struct('scenario',scenario,'moves',moves,'added',added,'matched',matched, ...
    'report',r,'jointErrorDeg',jointError,'blocks',blocks,'simSeconds',simSeconds, ...
    'loopSeconds',loopSeconds,'trace',trace,'leg',T.leg,'segments',[T.step T.data(:,13:16)]);
record = struct('name',name,'status',"passed",'diagnostic',"",'details',details,'seconds',toc(timer));
end
