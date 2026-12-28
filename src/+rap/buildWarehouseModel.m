function file = buildWarehouseModel(folder)
%BUILDWAREHOUSEMODEL Assemble a visible sampled-data warehouse without a saved trace.
name = 'warehouse_flow';
folder = char(folder);
if ~isfolder(folder)
    mkdir(folder);
end
file = fullfile(folder,[name '.slx']);
assert(~bdIsLoaded(name) && ~isfile(file),'rap:WarehouseModel','Use a fresh model directory.');
load_system('simulink');
z = rap.executionProgram(rap.executionOrder(rap.warehouseInput("s01")),1,false);
p = z.timing;
new_system(name);
guard = onCleanup(@()close_system(name,0));
set_param(name,'Solver','FixedStepDiscrete','SolverType','Fixed-step','FixedStep','tick', ...
    'StopTime','5400','ReturnWorkspaceOutputs','on','SaveTime','on','TimeSaveName','tout', ...
    'SaveOutput','off','SignalLogging','off','Location',[40 40 1510 810], ...
    'Description','E7 | Sampled execution of a precedence graph. Run the synthetic example or supply an executionProgram.');
w = get_param(name,'ModelWorkspace');
assignin(w,'tick',p.stepS);
assignin(w,'orderTable',z.book);
assignin(w,'stationConfig',z.parameters);
assignin(w,'startingState',z.initial);
device(name,'Route and process DAG','Sources/Constant',[65 112 207 162], ...
    'Cell claims, transfer conditions and action timing.','Value','orderTable','SampleTime','inf');
device(name,'Plant settings','Sources/Constant',[65 248 207 298], ...
    'Actor limits, bias, disturbances and final segment IDs.','Value','stationConfig','SampleTime','inf');
r = p.robots;
a = r+p.stations;
body = sprintf(['function [fleet,arms,shipping] = control(table,params,prior)\n' ...
    'c=rap.warehousePermit(table,prior,params);\n' ...
    'fleet=c(1:%d,:);\narms=c(%d:%d,:);\nshipping=c(%d:end,:);\nend\n'],r,r+1,a,a+1);
logic(name,'Supervisor',[323 86 501 479],body, ...
    'Authorize complete straight runs, turns and handoffs from prior acknowledgements.');
fleet = zone(name,'Vehicle drives',[654 82 835 177],'Seven mobile robots','Speed, yaw, lag and XY bias','green');
motorBank(fleet,r);
clockBank(zone(name,'Handling arms',[654 237 835 332],'Thirteen arm clocks', ...
    'Two doors, eight racks, three packing stations','blue'));
clockBank(zone(name,'Shipment',[654 392 835 487],'Transfer and truck', ...
    'Conveyors, loading and departure slots','blue'));
body = sprintf(['function [history,halt,feedback] = record(fleet,arms,shipping)\n' ...
    'a=[fleet;arms;shipping];\nfeedback=a(:,1:18);\n' ...
    'history=rap.warehouseSample(feedback,%d);\nhalt=all(feedback(:,1)==a(:,19));\nend\n'],r);
logic(name,'Recorder',[986 86 1141 479],body, ...
    'Save each actor completion, current grant, vehicle dynamics and pose. End on full completion.');
device(name,'Sample history','Sinks/To Workspace',[1281 110 1428 163], ...
    'One post-step row for every fixed sample.','VariableName','flowHistory','SaveFormat','Array', ...
    'MaxDataPoints','inf','Decimation','1');
device(name,'All work complete','Sinks/Stop Simulation',[1281 250 1428 303], ...
    'Stop only after the final segment from every processor.');
device(name,'Previous tick','Discrete/Unit Delay',[638 587 788 635], ...
    'One shared 50 ms boundary. No direct feedback.','InitialCondition','startingState', ...
    'SampleTime','tick','Orientation','left');
line(name,'Route and process DAG',1,'Supervisor',1,261,'schedule');
line(name,'Plant settings',1,'Supervisor',2,251,'limits');
line(name,'Previous tick',1,'Supervisor',3,274,'state');
blocks = {'Vehicle drives','Handling arms','Shipment'};
labels = {'drive','arm','ship'};
for j = 1:3
    line(name,'Supervisor',j,blocks{j},1,565,[labels{j} ' orders']);
    line(name,blocks{j},1,'Recorder',j,909,[labels{j} ' status']);
end
line(name,'Recorder',1,'Sample history',1,1204,'samples');
line(name,'Recorder',2,'All work complete',1,1230,'done');
line(name,'Recorder',3,'Previous tick',1,1215,'ack');
set_param(name,'ZoomFactor','FitSystem');
save_system(name,file);
end

function clockBank(path)
terminal(path,'Commands',true,[35 117 65 133]);
terminal(path,'Report',false,[481 117 511 133]);
logic(path,'Resource timers',[186 69 344 181],sprintf(['function y = execute(c)\n' ...
    'y=[rap.stationStep(c) c(:,19)];\nend\n']), ...
    'Separate busy intervals for each permitted action. Keep the resource until release.');
line(path,'Commands',1,'Resource timers',1,105,'commands');
line(path,'Resource timers',1,'Report',1,390,'completions');
set_param(path,'ZoomFactor','FitSystem');
end

function motorBank(path,count)
h = 105*count;
terminal(path,'Fleet input',true,[24 42+h/2 54 58+h/2]);
terminal(path,'Fleet output',false,[963 42+h/2 993 58+h/2]);
names = arrayfun(@(i)sprintf('r%d',i),1:count,'UniformOutput',false);
ports = strjoin(names,',');
code = sprintf('function [%s] = split(c)\n',ports);
for i = 1:count
    code = [code sprintf('r%d=c(%d,:);\n',i,i)];
end
logic(path,'Commands',[177 50 303 50+h],[code 'end'], ...
    'Dispatch a distinct independent parameter row to each vehicle.');
logic(path,'Feedback',[700 50 825 50+h], ...
    sprintf('function y = collect(%s)\ny=[%s];\nend',ports,strjoin(names,';')), ...
    'Concatenate individual observations in ascending fleet order.');
line(path,'Fleet input',1,'Commands',1,105,'dispatch');
line(path,'Feedback',1,'Fleet output',1,879,'fleet');
for r = 1:count
    y = 50+round((r-.5)*105);
    tag = sprintf('Vehicle %d',r);
    mdl = zone(path,tag,[413 y-32 582 y+32],sprintf('Drive R%d',r), ...
        'Identical sampled drive law','green');
    terminal(mdl,'Command',true,[40 97 70 113]);
    terminal(mdl,'Response',false,[490 97 520 113]);
    logic(mdl,'Discrete drive',[185 51 358 159],sprintf(['function y = drive(c)\n' ...
        'y=[rap.vehicleStep(c) c(19)];\nend']), ...
        'Acceleration envelope, stationary quarter turns, dwell, lag and constant displacement bias.');
    line(mdl,'Command',1,'Discrete drive',1,110,'grant');
    line(mdl,'Discrete drive',1,'Response',1,410,'pose');
    set_param(mdl,'ZoomFactor','FitSystem');
    line(path,'Commands',r,tag,1,355,['grant ' names{r}]);
    line(path,tag,1,'Feedback',r,640,['state ' names{r}]);
end
set_param(path,'ZoomFactor','FitSystem');
end

function child = zone(parent,name,pos,title,desc,tint)
child = [parent '/' name];
add_block('built-in/SubSystem',child,'Position',pos,'Description',desc);
mask = Simulink.Mask.create(child);
mask.Display = sprintf('disp(''%s'')',title);
mask.Description = desc;
if strcmp(tint,'green')
    color = '[0.82 0.96 0.89]';
else
    color = '[0.84 0.91 0.99]';
end
set_param(child,'BackgroundColor',color);
end

function terminal(m,name,in,pos)
kind = 'Outport';
if in
    kind = 'Inport';
end
add_block(['built-in/' kind],[m '/' name],'Port','1','Position',pos, ...
    'Description',[name ' signal at the current tick.']);
end

function device(m,name,lib,pos,desc,varargin)
path = [m '/' name];
add_block(['simulink/' lib],path,'Position',pos,'Description',desc,varargin{:});
titles = {'Route and process DAG','Plant settings','Sample history','All work complete'};
icons = {'orderTable','stationConfig','flowHistory','STOP'};
slot = find(strcmp(name,titles),1);
if ~isempty(slot)
    mask = Simulink.Mask.create(path);
    mask.Display = sprintf('disp(''%s'')',icons{slot});
    mask.Description = desc;
    mask.IconOpaque = 'opaque';
    set_param(path,'BackgroundColor','[0.98 0.96 0.87]');
end
end

function logic(m,name,pos,body,desc)
b = add_block('simulink/User-Defined Functions/MATLAB Function',[m '/' name],'Position',pos);
cfg = get_param(b,'MATLABFunctionConfiguration');
cfg.FunctionScript = body;
if isprop(cfg,'VectorOutputs1D')
    cfg.VectorOutputs1D = false;
end
set_param(b,'Position',pos,'Description',desc,'BackgroundColor','[0.92 0.94 0.97]');
end

function line(m,left,i,right,j,x,name)
a = get_param([m '/' left],'PortHandles');
b = get_param([m '/' right],'PortHandles');
u = get_param(a.Outport(i),'Position');
v = get_param(b.Inport(j),'Position');
points = unique([u;x u(2);x v(2);v],'rows','stable');
wire = add_line(m,points);
set_param(wire,'Name',name);
end
