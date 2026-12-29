function h = drawRack(clip,f,viewIndex,h)
%DRAWRACK Animate real capsule endpoints and the flange-mounted tool in a cutaway.
%   Inputs - Transfer clip, kinematic sample, camera index and optional prior handles.
%   Outputs - Updated cutaway with moving joints and load.
%   Units - mm for lengths, degrees for joints or yaw and kg for masses.
%   Errors - No named project error is declared here.
if nargin<4 || isempty(h)
    h = create(clip);
end
for k = 1:numel(h.shell)
    pair = f.links(:,:,k);
    axis = diff(pair);
    unit = axis/norm(axis);
    u = cross(unit,f.radial(k,:));
    u = u/norm(u);
    v = cross(unit,u);
    r = clip.station.arm.capsules(k).radiusMm;
    points = pair(1,:)+r*(h.tube*[u;v;unit])+h.side*axis;
    set(h.shell(k),'Vertices',points);
end
offset = 0;
for k = 1:size(clip.station.tool,1)
    sizeMm = clip.station.tool(k,:);
    h.tool(k).Vertices = corners(f.flange+(offset+sizeMm(1)/2)*f.basis(1,:),sizeMm,f.basis);
    offset = offset+sizeMm(1);
end
for k = 1:size(f.boxes,1)
    center = f.boxes(k,1:3);
    yaw = f.boxes(k,4);
    R = [cosd(yaw) sind(yaw) 0;-sind(yaw) cosd(yaw) 0;0 0 1];
    h.payload(k).Vertices = corners(center,clip.sizeMm,R);
    h.band(k).Vertices = corners(center+[0 0 0.5],[0.15*clip.sizeMm(1) clip.sizeMm(2)+2 clip.sizeMm(3)+1],R);
end
if viewIndex==1
    position = [0 0 1150];
    axis = [1.5 1.05 1.25];
    height = 5480;
    h.view.String = "01   /   STATION";
else
    % Follow the actual tool at a fixed offset, with the opening in frame.
    position = f.flange+185*f.basis(1,:);
    axis = [1.3 1.05 0.69];
    height = 2110;
    h.view.String = "02   /   GRIP DETAIL";
end
camera = position+11000*axis/norm(axis);
set(h.axes,'CameraPosition',camera,'CameraTarget',position,'CameraUpVector',[0 0 1], ...
    'CameraViewAngle',2*atand(height/22000));
h.clock.String = sprintf('%05.2f s',f.timeS);
h.active.String = clip.id(f.index);
h.active.Color = h.color(f.index,:);
h.operation.String = h.jobs(f.index);
h.action.String = f.action;
h.grip.String = "OPEN";
h.grip.Color = h.muted;
if f.loaded
    h.grip.String = "HOLDING";
    h.grip.Color = h.ink;
elseif any(f.action==["GRIP" "RELEASE"])
    h.grip.String = f.action;
end
for k = 1:6
    h.angle(k).String = sprintf('%7.2f',f.qDeg(k));
end
h.progress.XData = [0 1920 1920 0]*f.timeS/clip.seconds;
end

function h = create(clip)
s = clip.station;
ink = [19 45 67]/255;
blue = [19 109 166]/255;
steel = [138 160 174]/255;
muted = [69 96 115]/255;
pale = [223 233 238]/255;
paper = [245 248 250]/255;
white = [1 1 1];
color = [0.92 0.55 0.06;0.02 0.63 0.54];
h.figure = figure('Visible','off','Units','pixels','Position',[10 10 1920 1080], ...
    'MenuBar','none','ToolBar','none','NumberTitle','off','Resize','off','Color',paper, ...
    'InvertHardcopy','off','PaperUnits','inches','PaperSize',[19.2 10.8], ...
    'PaperPosition',[0 0 19.2 10.8]);
ax = axes('Parent',h.figure,'Units','normalized','Position',[0 0 0.75 0.916], ...
    'Visible','off','NextPlot','add','DataAspectRatio',[1 1 1],'Projection','orthographic', ...
    'XLim',[-6000 6000],'YLim',[-6000 6000],'ZLim',[-5000 6500], ...
    'CameraViewAngleMode','manual','CameraUpVector',[0 0 1],'SortMethod','depth');
h.axes = ax;
h.ink = ink;
h.color = color;
h.muted = muted;
h.jobs = ["STORE" "RETRIEVE"];
% Floor shadow, base and raised mounting plate.
block(ax,[0 0 -45],[4040 4040 80],eye(3),pale);
block(ax,[0 0 545],[250 250 1090],eye(3),steel);
block(ax,[0 0 1090],[340 340 20],eye(3),ink);
block(ax,[0 0 22],[520 520 44],eye(3),ink);
% Remove the near (+Y) rack face for the camera. The checking model keeps it.
for face = [-90 180]
    R = [cosd(face) sind(face) 0;-sind(face) cosd(face) 0;0 0 1];
    at = s.offset(s.heading==face);
    for t = min(at)-300:600:max(at)+300
        for a = [1270 1930]
            block(ax,[a t 1320]*R,[40 40 2640],R,steel);
        end
    end
    width = max(at)-min(at)+600;
    for z = s.level
        block(ax,[1600 mean(at) z-20]*R,[700 width 40],R,muted);
        block(ax,[1260 mean(at) z-17]*R,[23 width 32],R,blue);
    end
end
for c = find(s.heading~=90)
    for level = 1:numel(s.level)
        if any(clip.columns==c & clip.levels==level) || mod(3*c+level,4)>1
            continue
        end
        yaw = s.heading(c);
        R = [cosd(yaw) sind(yaw) 0;-sind(yaw) cosd(yaw) 0;0 0 1];
        height = 210+40*mod(c+level,4);
        block(ax,[1520 s.offset(c) s.level(level)+height/2]*R,[560 425 height],R,[0.66 0.75 0.79]);
    end
end
% Four individually supported belt decks span the same lane centers as the audit.
for lane = s.lane
    block(ax,[1605 lane 335],[625 315 670],eye(3),steel);
    block(ax,[1605 lane 655],[790 490 78],eye(3),muted);
    block(ax,[1605 lane 697],[790 450 6],eye(3),ink);
    for x = 1250:95:1950
        block(ax,[x lane 699],[18 436 2],eye(3),steel);
    end
end
for k = 1:2
    h.payload(k) = block(ax,[0 0 0],clip.sizeMm,eye(3),color(k,:));
    h.band(k) = block(ax,[0 0 0],clip.sizeMm,eye(3),[1 0.96 0.83]);
end
h.tool(1) = block(ax,[0 0 0],s.tool(1,:),eye(3),ink);
h.tool(2) = block(ax,[0 0 0],s.tool(2,:),eye(3),[0.13 0.80 0.80]);
% A pair of hemispheres connected by a tangent cylinder on each link.
theta = 0:12:360;
phi = [-90:10:0 0:10:90].';
x = cosd(phi)*cosd(theta);
y = cosd(phi)*sind(theta);
z = sind(phi)*ones(size(theta));
offset = [zeros(numel(phi)/2,1);ones(numel(phi)/2,1)]*ones(size(theta));
[faces,h.tube] = surf2patch(x,y,z,'triangles');
h.side = offset(:);
for k = 1:numel(s.arm.capsules)
    shade = blue;
    if any(k==[1 2 4 6 8])
        shade = ink;
    end
    mesh = faces;
    if any(k==[2 4 7 8])
        % The preceding equal-radius capsule already covers this end ball.
        zLocal = h.tube(:,3);
        mesh = faces(all(zLocal(faces)>=0,2),:);
    end
    h.shell(k) = patch(ax,'Faces',mesh,'Vertices',h.tube,'FaceColor',shade, ...
        'EdgeColor','none','FaceLighting','gouraud','AmbientStrength',0.52, ...
        'DiffuseStrength',0.57,'SpecularStrength',0.28);
end
light(ax,'Style','infinite','Position',[3 4 7],'Color',[1 1 1]);
light(ax,'Style','infinite','Position',[-3 -2 3],'Color',[0.53 0.64 0.77]);
panel = axes('Parent',h.figure,'Units','normalized','Position',[0 0 1 1],'NextPlot','add', ...
    'XLim',[0 1920],'YLim',[0 1080],'Visible','off','Color','none','SortMethod','childorder');
bar(panel,[1440 0 480 995],white);
bar(panel,[0 995 1920 85],ink);
h.progress = bar(panel,[0 988 1920 7],[0.13 0.75 0.74]);
caption(panel,45,1037,"UR20   /   RACK ISLAND  01",21,white);
h.view = caption(panel,637,1037,"",15,[0.57 0.81 0.86]);
caption(panel,1215,1037,"2x SPEED",14,white);
h.clock = caption(panel,1500,1037,"",22,white);
h.operation = caption(panel,1484,919,"",15,muted);
h.active = caption(panel,1480,843,"",38,ink);
h.action = caption(panel,1484,768,"",15,ink);
bar(panel,[1484 725 378 2],pale);
caption(panel,1484,669,"VACUUM",13,muted);
h.grip = caption(panel,1690,669,"",15,ink);
caption(panel,1484,590,"JOINT ANGLES",14,ink);
caption(panel,1760,590,"DEG",12,muted);
for i = 1:6
    y = 580-61*i;
    caption(panel,1484,y,"J"+string(i),15,muted);
    h.angle(i) = caption(panel,1798,y,"",18,ink);
    h.angle(i).HorizontalAlignment = 'right';
end
bar(panel,[1484 163 378 2],pale);
caption(panel,1484,113,"SYNTHETIC   /   CUTAWAY",13,muted);
caption(panel,1484,65,"Geometry and timing only",13,muted);
end

function obj = block(ax,center,dims,R,color)
faces = [4 3 2 1;5 6 7 8;1 2 6 5;2 3 7 6;3 4 8 7;4 1 5 8];
obj = patch(ax,'Vertices',corners(center,dims,R),'Faces',faces,'FaceColor',color, ...
    'EdgeColor',color*0.65,'LineWidth',0.55,'FaceLighting','flat','AmbientStrength',0.69, ...
    'DiffuseStrength',0.37,'SpecularStrength',0.03);
end

function pts = corners(center,dims,R)
xy = [-1 -1;1 -1;1 1;-1 1];
pts = center+([xy -ones(4,1);xy ones(4,1)].*(dims/2))*R;
end

function obj = bar(ax,r,c)
obj = patch(ax,r(1)+r(3)*[0 1 1 0],r(2)+r(4)*[0 0 1 1],c,'EdgeColor','none');
end

function obj = caption(ax,x,y,value,sz,c)
obj = text(ax,x,y,value,'FontName','Arial','FontSize',sz,'FontWeight','bold', ...
    'Interpreter','none','Color',c,'VerticalAlignment','middle');
end
