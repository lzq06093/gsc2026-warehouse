function [H,info] = simWarehouse(z,folder,imageFile)
%SIMWAREHOUSE Simulate this program in an isolated model workspace.
if nargin<3
    imageFile = "";
end
folder = char(folder);
name = 'warehouse_flow';
file = fullfile(folder,[name '.slx']);
assert(~bdIsLoaded(name),'rap:WarehouseModel','Use a new simulation session.');
cfg = Simulink.fileGenControl('getConfig');
restore = onCleanup(@()Simulink.fileGenControl('setConfig','config',cfg));
Simulink.fileGenControl('set','CacheFolder',fullfile(folder,'cache'), ...
    'CodeGenFolder',fullfile(folder,'generated'),'createDir',true);
if ~isfile(file)
    rap.buildWarehouseModel(folder);
end
load_system(file);
guard = onCleanup(@()close_system(name,0));
if strlength(string(imageFile))>0
    print(['-s' name],'-dpng','-r115',char(imageFile));
end
info = inspect(name,z.timing.robots);
in = Simulink.SimulationInput(name);
in = in.setVariable('orderTable',z.book,'Workspace',name);
in = in.setVariable('stationConfig',z.parameters,'Workspace',name);
in = in.setVariable('startingState',z.initial,'Workspace',name);
in = in.setModelParameter('StopTime',num2str((z.maxTick-1)*z.timing.stepS,16));
out = sim(in);
H = out.flowHistory;
if ndims(H)==3
    H = squeeze(H).';
end
initial = rap.warehouseSample(z.initial,z.timing.robots);
assert(size(H,2)==numel(initial) && size(H,1)==numel(out.tout) && ...
    all(isfinite(H),'all') && max(abs(out.tout(:)-(0:size(H,1)-1).'*z.timing.stepS))<=1e-9, ...
    'rap:WarehouseSignal','Unexpected sampled state or time grid.');
assert(isequal(H(end,1:z.timing.agents).',z.parameters(:,1)), ...
    'rap:ExecutionTimeout','Unfinished model at the horizon.');
H = [initial;H];
end

function info = inspect(model,count)
systems = {model,[model '/Vehicle drives'],[model '/Handling arms'],[model '/Shipment']};
for k = 1:count
    systems{end+1} = [model '/Vehicle drives/Vehicle ' num2str(k)];
end
blocks = 0;
signals = 0;
for j = 1:numel(systems)
    units = find_system(systems{j},'LookUnderMasks','all','SearchDepth',1,'Type','Block');
    units = setdiff(units,systems(j));
    assert(~isempty(units),'rap:WarehouseModel','Blank subsystem.');
    for b = 1:numel(units)
        block = units{b};
        assert(~isempty(get_param(block,'Description')),'rap:WarehouseModel','Missing block description.');
        ports = get_param(block,'PortHandles');
        for h = reshape([ports.Inport ports.Outport],1,[])
            assert(get_param(h,'Line')~=-1,'rap:WarehouseModel','Disconnected port.');
        end
        for h = reshape(ports.Outport,1,[])
            line = get_param(h,'Line');
            pts = get_param(line,'Points');
            assert(~isempty(get_param(line,'Name')) && all(any(diff(pts,1,1)==0,2)), ...
                'rap:WarehouseModel','Missing signal name or diagonal.');
            signals = signals+1;
        end
    end
    blocks = blocks+numel(units);
end
info = struct('systems',numel(systems),'blocks',blocks,'signals',signals);
end
