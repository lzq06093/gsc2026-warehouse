function [log,info] = simCell(T,options)
%SIMCELL Run the model with per-experiment model-workspace overrides.
if nargin < 2
    options = struct();
end
if size(T.data,1) > 1000
    error('rap:CellCapacity','More than 1000 segments.');
end
folder = fullfile(fileparts(fileparts(fileparts(mfilename('fullpath')))),'out','cell');
if isfield(options,'folder')
    folder = options.folder;
end
if ~isfolder(folder)
    mkdir(folder);
end
folder = char(folder);
mdl = 'pallet_cell';
file = fullfile(folder,[mdl '.slx']);
cfg = Simulink.fileGenControl('getConfig');
restore = onCleanup(@() Simulink.fileGenControl('setConfig','config',cfg));
Simulink.fileGenControl('set','CacheFolder',fullfile(folder,'cache'), ...
    'CodeGenFolder',fullfile(folder,'generated'),'createDir',true);
if ~bdIsLoaded(mdl)
    if ~isfile(file)
        rap.buildCell(folder);
    end
    load_system(file);
    cleanup = onCleanup(@() close_system(mdl,0));
elseif ~strcmp(get_param(mdl,'FileName'),file)
    error('rap:CellExists','Different model with the same name already loaded.');
end
p = rap.cellTiming();
stop = [0 0];
fail = 0;
if isfield(options,'stopSamples') && ~isempty(options.stopSamples)
    stop = options.stopSamples;
end
if isfield(options,'failRow')
    fail = options.failRow;
end
data = zeros(1000,size(T.data,2));
data(1:size(T.data,1),:) = T.data;
in = Simulink.SimulationInput(mdl);
in = in.setVariable('motionRows',data,'Workspace',mdl);
in = in.setVariable('initialQ',T.data(1,1:6),'Workspace',mdl);
in = in.setVariable('brakeStart',stop(1)*p.stepS,'Workspace',mdl);
in = in.setVariable('brakeEnd',stop(2)*p.stepS,'Workspace',mdl);
in = in.setVariable('faultRow',fail,'Workspace',mdl);
out = sim(in);
log = out.cellLog;
if ndims(log) == 3
    log = squeeze(log).';
end
if size(log,2) ~= 23 || numel(out.tout) ~= size(log,1) || ...
        any(abs(out.tout(:)-(0:size(log,1)-1).'*p.stepS) > 1e-9) || any(~isfinite(log),'all')
    error('rap:CellSignal','Invalid sample grid or channel shape.');
end
if ~ismember(log(end,2),[5 6])
    error('rap:CellTimeout','No terminal state in 1200 seconds.');
end
allBlocks = find_system(mdl,'LookUnderMasks','all','FollowLinks','on','Type','Block');
info = struct('top',numel(find_system(mdl,'SearchDepth',1,'Type','Block')), ...
    'inclusive',numel(allBlocks),'nonvirtual',nnz(strcmp(get_param(allBlocks,'Virtual'),'off')));
assert(info.top <= 14 && info.inclusive <= 1000,'rap:CellSize','Block budget exceeded.');
end
