function file = buildCell(folder)
%BUILDCELL Create a self-contained example, with all executable logic in source.
if ~isfolder(folder)
    mkdir(folder);
end
name = 'pallet_cell';
file = fullfile(folder,[name '.slx']);
if bdIsLoaded(name) || isfile(file)
    error('rap:CellExists','Use a fresh folder and close the existing model first.');
end
p = rap.cellTiming();
load_system('simulink');
new_system(name);
closeModel = onCleanup(@() close_system(name,0));
set_param(name,'Solver','FixedStepDiscrete','SolverType','Fixed-step','FixedStep','tick', ...
    'StopTime','1200','ReturnWorkspaceOutputs','on','SaveTime','on','TimeSaveName','tout', ...
    'SaveOutput','off','SignalLogging','off','Location',[40 40 1240 760]);
w = get_param(name,'ModelWorkspace');
T = rap.cellTable(rap.recallStation(),"A");
assignin(w,'tick',p.stepS);
assignin(w,'kp',p.gain);
assignin(w,'lag',p.lagS);
assignin(w,'limits',p.speedLimit);
assignin(w,'initialQ',T.data(1,1:6));
assignin(w,'motionRows',[T.data;zeros(1000-size(T.data,1),size(T.data,2))]);
assignin(w,'brakeStart',0);
assignin(w,'brakeEnd',0);
assignin(w,'faultRow',0);
% Top-level data and feedback paths. The two delays are explicit clock boundaries.
block(name,'Motion table','Sources/Constant',[80 236 220 278],'Value','motionRows','SampleTime','inf');
stopSignal(subsystem(name,'Stop request',[80 304 220 346]));
block(name,'Control state','Discrete/Unit Delay',[365 534 490 576], ...
    'InitialCondition','[1 0 1 0 1 0]','SampleTime','tick','Orientation','left');
block(name,'Sensor state','Discrete/Unit Delay',[710 604 830 646], ...
    'InitialCondition','[0 0]','SampleTime','tick','Orientation','left');
functionBlock(name,'Controller',[340 130 540 470], ...
    'function [targets,halt,logData,valve,updated] = control(q,v,table,stop,state,sensor)', ...
    '[updated,targets,valve,logData,halt] = rap.cellControl(table,state,q,v,sensor,stop);');
servo(subsystem(name,'Joint servo',[755 104 940 194]));
block(name,'Finish','Sinks/Stop Simulation',[790 228 865 255]);
block(name,'Run history','Sinks/To Workspace',[777 280 927 320], ...
    'VariableName','cellLog','SaveFormat','Array','MaxDataPoints','inf','Decimation','1');
block(name,'Tracking scope','Sinks/Scope',[1000 280 1050 320],'OpenAtSimulationStart','off','ShowName','on');
functionBlock(name,'Vacuum sensor',[755 352 940 496], ...
    'function reading = vacuum(valve,fault,previous)', ...
    'reading = rap.cellVacuum(valve,previous,fault);');
block(name,'Fault row','Sources/Constant',[605 408 695 440],'Value','faultRow','SampleTime','inf');
% Connect the forward path and route the returns around the outside.
wire(name,'Motion table',1,'Controller',3,270);
wire(name,'Stop request',1,'Controller',4,260);
wire(name,'Controller',1,'Joint servo',1,680);
wire(name,'Controller',2,'Finish',1,645);
wire(name,'Controller',3,'Run history',1,645);
wire(name,'Controller',4,'Vacuum sensor',1,600);
wire(name,'Fault row',1,'Vacuum sensor',2,720);
wire(name,'Controller',5,'Control state',1,570);
wire(name,'Control state',1,'Controller',5,280);
wire(name,'Vacuum sensor',1,'Sensor state',1,1080);
wire(name,'Sensor state',1,'Controller',6,310);
wire(name,'Joint servo',1,'Controller',1,[980 85 310]);
wire(name,'Joint servo',2,'Controller',2,[1020 45 270]);
branch(name,'Controller',3,'Tracking scope',1,[620 342 970]);
branch(name,'Sensor state',1,'Vacuum sensor',3,550);
set_param(name,'ZoomFactor','FitSystem');
save_system(name,file);
end

function stopSignal(m)
block(m,'Assert','Sources/Step',[40 55 110 95], ...
    'Time','brakeStart','Before','0','After','1','SampleTime','tick');
block(m,'Clear','Sources/Step',[40 155 110 195], ...
    'Time','brakeEnd','Before','0','After','1','SampleTime','tick');
sumBlock(m,'Difference',[215 95 260 155],'+-');
port(m,'stop',1,[365 118 395 132],false);
wire(m,'Assert',1,'Difference',1,155);
wire(m,'Clear',1,'Difference',2,165);
wire(m,'Difference',1,'stop',1,310);
end

function servo(m)
% Each path carries all six joints. Integrators implement forward Euler.
port(m,'targets',1,[30 145 60 159],true);
block(m,'Split','Signal Routing/Demux',[117 80 122 220],'Outputs','[6 6]');
sumBlock(m,'Angle error',[235 65 270 125],'+-');
sumBlock(m,'Increment',[235 212 270 272],'-+');
gain(m,'Position gain','kp',[315 72 390 118]);
gain(m,'Feedforward','1/tick',[315 219 390 265]);
sumBlock(m,'Demand',[455 137 490 197],'++');
block(m,'Speed limits','Discontinuities/Saturation',[535 145 595 189], ...
    'UpperLimit','limits','LowerLimit','-limits');
sumBlock(m,'Rate error',[665 152 700 212],'+-');
gain(m,'Response','1/lag',[753 159 818 205]);
integrator(m,'Speed','0',[870 158 940 206]);
integrator(m,'Angle','initialQ',[1005 158 1075 206]);
port(m,'q',1,[1160 175 1190 189],false);
port(m,'v',2,[1160 305 1190 319],false);
wire(m,'targets',1,'Split',1,90);
wire(m,'Split',1,'Angle error',1,190);
wire(m,'Split',2,'Increment',2,150);
wire(m,'Angle error',1,'Position gain',1,290);
wire(m,'Increment',1,'Feedforward',1,290);
wire(m,'Position gain',1,'Demand',1,420);
wire(m,'Feedforward',1,'Demand',2,420);
wire(m,'Demand',1,'Speed limits',1,510);
wire(m,'Speed limits',1,'Rate error',1,625);
wire(m,'Rate error',1,'Response',1,725);
wire(m,'Response',1,'Speed',1,840);
wire(m,'Speed',1,'Angle',1,973);
wire(m,'Angle',1,'q',1,1110);
branch(m,'Split',1,'Increment',1,170);
branch(m,'Angle',1,'Angle error',2,[1110 30 210]);
branch(m,'Speed',1,'Rate error',2,[972 312 630]);
[~,out] = pins(m,'Speed',1,'v',1);
add_line(m,[972 312;out]);
set_param(m,'ZoomFactor','FitSystem');
end

function m = subsystem(parent,name,box)
m = [parent '/' name];
add_block('built-in/SubSystem',m,'Position',box,'BackgroundColor','lightBlue');
end

function port(m,name,n,box,input)
kind = 'Outport';
if input
    kind = 'Inport';
end
add_block(['built-in/' kind],[m '/' name],'Port',num2str(n),'Position',box);
end

function integrator(m,name,initial,box)
block(m,name,'Discrete/Discrete-Time Integrator',box,'IntegratorMethod','Integration: Forward Euler', ...
    'SampleTime','tick','InitialCondition',initial,'BackgroundColor','lightBlue');
end

function gain(m,name,value,box)
block(m,name,'Math Operations/Gain',box,'Gain',value, ...
    'Multiplication','Element-wise(K.*u)');
end

function sumBlock(m,name,box,signs)
block(m,name,'Math Operations/Sum',box,'Inputs',signs,'IconShape','rectangular');
end

function block(m,name,lib,box,varargin)
add_block(['simulink/' lib],[m '/' name],'Position',box,varargin{:});
end

function functionBlock(m,name,box,header,body)
path = [m '/' name];
b = add_block('simulink/User-Defined Functions/MATLAB Function',path,'Position',box);
cfg = get_param(b,'MATLABFunctionConfiguration');
cfg.FunctionScript = sprintf('%s\n%s\nend\n',header,body);
if isprop(cfg,'VectorOutputs1D')
    cfg.VectorOutputs1D = true;
end
set_param(b,'Position',box,'BackgroundColor','lightBlue');
end

function [a,b] = pins(m,src,i,dst,j)
from = get_param([m '/' src],'PortHandles');
to = get_param([m '/' dst],'PortHandles');
a = get_param(from.Outport(i),'Position');
b = get_param(to.Inport(j),'Position');
end

function wire(m,src,i,dst,j,via)
[a,b] = pins(m,src,i,dst,j);
if isscalar(via)
    points = [a;via a(2);via b(2);b];
else
    points = [a;via(1) a(2);via(1) via(2);via(3) via(2);via(3) b(2);b];
end
add_line(m,unique(points,'rows','stable'));
end

function branch(m,src,i,dst,j,via)
[a,b] = pins(m,src,i,dst,j);
start = [via(1) a(2)];
if isscalar(via)
    points = [start;via b(2);b];
else
    points = [start;via(1) via(2);via(3) via(2);via(3) b(2);b];
end
add_line(m,unique(points,'rows','stable'));
end
