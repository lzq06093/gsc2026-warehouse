function h = drawOrbit(p,f,h)
%DRAWORBIT Draw the fixed and orbital views of the warehouse on a common mesh.
% Inputs - An orbitPlan, an orbitFrame, and optional existing graphics handles.
% Outputs - Handles of the invisible full-HD figure and dynamic geometry.
% Units - Millimetres, degrees and seconds.
% Errors - film:OrbitMesh rejects an invalid moving part.
if nargin<3
    h = canvas(p);
end
c = f.clock;
[b,t] = moving(p,f,h.palette);
[V,F,C] = meshData(b,t);
set(h.mobile,'Vertices',V,'Faces',F,'FaceVertexCData',C);
camera(h.axes,c);
h.bounds = limits(h.axes,[h.static;V]);
h.time.String = sprintf('%02d:%04.1f',floor(c.timeS/60),mod(c.timeS,60));
if c.orbit
    h.view.String = "02   /   ORBIT";
elseif c.index<151
    h.view.String = "01   /   FIXED";
else
    h.view.String = "03   /   FIXED";
end
h.progress.XData = [48 48+1824*c.index/(c.frames-1)];
h.stock.String = sprintf('%02d',f.counts(6));
h.working.String = sprintf('%d / %d',nnz(f.active(1:8,1)),size(p.home,1));
h.loads.String = sprintf('%d / %d',nnz(f.fleet(:,3)),size(f.fleet,1));
h.staged.String = sprintf('%02d',f.counts(8));
if any(f.fleet(:,4))
    h.live.String = "R3    /    STOPPED";
    h.live.Color = [255 161 118]/255;
    h.beacon.MarkerFaceColor = h.live.Color;
elseif ~isempty(f.pending)
    h.live.String = "RECALL    /    OPEN";
    h.live.Color = [255 203 107]/255;
    h.beacon.MarkerFaceColor = h.live.Color;
else
    h.live.String = "FLEET    /    ONLINE";
    h.live.Color = [109 239 207]/255;
    h.beacon.MarkerFaceColor = h.live.Color;
end
end

function h = canvas(p)
c.paper = [242 246 248];
c.floor = [196 215 222];
c.ink = [15 42 62];
c.beam = [53 86 110];
c.steel = [145 170 183];
c.white = [242 248 248];
c.cyan = [9 161 166];
c.sea = [46 223 211];
c.amber = [255 157 43];
c.yellow = [255 201 56];
c.alert = [243 81 52];
c.blue = [40 113 153];
h.palette = c;
fig = figure('Visible','off','Units','pixels','Position',[10 10 1920 1080], ...
    'PaperUnits','inches','PaperSize',[19.2 10.8],'PaperPosition',[0 0 19.2 10.8], ...
    'MenuBar','none','ToolBar','none','NumberTitle','off','Resize','off', ...
    'Color',c.paper/255,'InvertHardcopy','off');
h.figure = fig;
ax = axes('Parent',fig,'Units','normalized','Position',[0 0 1 1], ...
    'Color','none','NextPlot','add','Visible','off','Projection','orthographic', ...
    'DataAspectRatio',[1 1 1],'XLim',[-8000 30000],'YLim',[-8000 24000], ...
    'ZLim',[-5000 9000],'SortMethod','depth','CameraUpVector',[0 0 1], ...
    'CameraViewAngleMode','manual','CameraPositionMode','manual','CameraTargetMode','manual');
h.axes = ax;
[b,t] = staticParts(p,c);
[V,F,C] = meshData(b,t);
patch('Parent',ax,'Vertices',V,'Faces',F,'FaceVertexCData',C, ...
    'FaceColor','flat','EdgeColor','none','FaceLighting','none');
h.static = V;
h.mobile = patch('Parent',ax,'Vertices',V(1:8,:),'Faces',[1 2 3 4], ...
    'FaceVertexCData',[0 0 0],'FaceColor','flat','EdgeColor','none','FaceLighting','none');
a = axes('Parent',fig,'Units','normalized','Position',[0 0 1 1],'NextPlot','add', ...
    'XLim',[0 1920],'YLim',[0 1080],'YDir','reverse','Color','none','Visible','off');
line(a,[50 96],[42 42],'Color',c.cyan/255,'LineWidth',4);
note(a,112,42,'MATERIAL FLOW     /     WAREHOUSE',12,c.blue,'left');
note(a,48,87,'Eight storage islands',26,c.ink,'left');
note(a,1870,40,'SYNTHETIC REPLAY     /     6x SPEED',12,c.blue,'right');
h.view = note(a,1644,85,'01   /   FIXED',15,c.beam,'right');
h.time = note(a,1870,85,'06:30.0',25,c.ink,'right');
line(a,[1678 1678],[67 104],'Color',c.steel/255,'LineWidth',1);
patch(a,[0 1920 1920 0],[979 979 1080 1080],c.ink/255,'EdgeColor','none');
line(a,[48 1872],[982 982],'Color',c.beam/255,'LineWidth',2.5);
h.progress = line(a,[48 48],[982 982],'Color',c.sea/255,'LineWidth',2.5);
labels = ["Stored cartons" "Rack arms busy" "Loaded vehicles" "At feeds"];
at = [50 383 790 1207];
digits = [313 708 1115 1410];
for k = 1:numel(at)
    note(a,at(k),1030,labels(k),14,[197 217 228],'left');
    if k>1
        line(a,[1 1]*(at(k)-35),[1014 1046],'Color',c.beam/255,'LineWidth',1);
    end
    items(k) = note(a,digits(k),1030,'00',22,c.white,'right');
end
h.stock = items(1);
h.working = items(2);
h.loads = items(3);
h.staged = items(4);
h.beacon = line(a,1563,1030,'Marker','o','MarkerSize',8,'MarkerEdgeColor','none', ...
    'MarkerFaceColor',c.sea/255);
h.live = note(a,1590,1030,'FLEET    /    ONLINE',15,c.sea,'left');
end

function h = note(ax,x,y,value,sizePt,rgb,side)
h = text(ax,x,y,value,'FontName','Arial','FontSize',sizePt,'FontWeight','bold', ...
    'HorizontalAlignment',side,'VerticalAlignment','middle','Color',rgb/255,'Interpreter','none');
end

function camera(ax,c)
theta = c.azimuth;
el = c.elevation;
target = [11000 7980 1030];
x = cosd(theta);
y = sind(theta);
eye = target+52000*[x*cosd(el) y*cosd(el) sind(el)];
a = sqrt(x^2+0.012);
b = sqrt(y^2+0.012);
spanX = (22400*b+17800*a)/1.70;
spanY = ((22400*a+17800*b)*sind(el)+3450*cosd(el))/0.8;
height = (spanX+spanY+sqrt((spanX-spanY)^2+950^2))/2;
set(ax,'CameraTarget',target,'CameraPosition',eye,'CameraUpVector',[0 0 1], ...
    'CameraViewAngle',2*atand(height/104000));
end

function bounds = limits(ax,V)
ray = ax.CameraPosition-ax.CameraTarget;
r = norm(ray);
ray = ray/r;
right = cross([0 0 1],ray);
right = right/norm(right);
up = cross(ray,right);
scale = 540/(r*tand(ax.CameraViewAngle/2));
px = [960 540]+(V-ax.CameraTarget)*[right.' -up.']*scale;
bounds = [min(px,[],1) max(px,[],1) atan2d(ray(2),ray(1)) asind(ray(3))];
end

function [B,T] = staticParts(p,c)
B = zeros(5200,10);
T = zeros(180,10);
n = 0;
nt = 0;
m = p.map;
pitch = m.cellMm;
w = m.width*pitch;
mid = [w/2 7990];
edge = [w+380 17700];
for j = 6:-1:1
    pad = 65*j;
    tint = (c.paper-(7-j)*[7 6 5])/1.0561;
    flat([mid+[130 -150] -435+j*(-2)],[edge+pad 4],tint);
end
flat([mid -240],[edge 380],c.ink);
flat([mid -78],[edge+12 36],c.cyan);
flat([mid -34],[edge+20 60],c.steel);
flat([mid -13],[edge-[24 24] 26],c.floor);
for x = 1:m.width
    for y = 1:max(m.cells(:,2))
        k = 1.0-0.026*mod(x+y,2);
        if m.walkable(y,x)
            flat([([x y]-0.5)*pitch 1],[pitch-16 pitch-16 4],k*[213 226 229]);
        end
    end
end
for x = [5 7 16 18]
    up = 2*ismember(x,[5 16])-1;
    for j = 4:2:12
        for side = [-1 1]
            block([(x-0.5)*pitch+92*side (j-0.5)*pitch 7],[256 56 5], ...
                side*up*(-38),[135 170 178]);
        end
    end
end
for j = 1:size(m.robots,1)
    xy = (m.robots(j,:)-0.5)*pitch;
    flat([xy 6],[834 838 5],c.steel);
    flat([xy 11],[755 760 6],c.floor);
    flat([xy-[0 315] 16],[450 60 5],c.cyan);
end
for x = 0:2:21
    for y = [-791 16760]
        flat([500+x*pitch y 8],[820 66 8],c.white);
    end
end
r = p.station;
for j = 1:size(m.rackBaseMm,1)
    center = m.rackBaseMm(j,1:2);
    face = m.facing(j);
    flat([center 6],[3980 3980 10],[164 187 195]);
    flat([center 13],[3820 3820 8],[179 201 207]);
    for h = unique(r.heading)
        u = face*[cosd(h) sind(h)];
        v = [-u(2) u(1)];
        slots = r.offset(r.heading==h);
        left = min(slots)-300;
        right = max(slots)+300;
        middle = (left+right)/2;
        width = right-left;
        for q = left:600:right
            for dist = [1250 1930]
                xy = center+dist*u+q*v;
                block([xy 1310],[48 44 2620],h,c.beam);
                block([xy 84],[80 72 168],h,c.amber);
            end
        end
        for level = r.level
            for dist = [1274 1570 1880]
                paint = c.steel;
                if dist==1880
                    paint = c.blue;
                end
                block([center+u*dist+v*middle level-25],[85 width 50],h,paint);
            end
            for pos = slots
                block([center+u*1420+v*pos level-11],[305 350 22],h,c.steel);
            end
        end
        for dist = [1250 1930]
            block([center+u*dist+v*middle 2610],[64 width+78 80],h,c.cyan);
        end
        for side = [left right]
            block([center+u*1590+v*side 2610],[712 48 80],h,c.cyan);
        end
    end
    flat([center 57],[600 600 80],c.ink);
    post(center,96,m.rackBaseMm(j,3),165,c.steel);
    post(center,230,335,171,c.cyan);
    post(center,1020,1100,212,c.ink);
    for side = [-1 1]
        ctr = center+[face*1590 580*side];
        flat([ctr 340],[640 910 628],c.beam);
        flat([ctr 647],[766 1060 50],c.ink);
        for pos = -420:105:420
            flat([ctr+[0 pos] 683],[718 69 34],c.steel);
        end
        flat([ctr+[366*face 0] 462],[26 696 125],c.sea);
    end
end
for j = 1:size(p.port,1)
    mount(p.port(j,:));
    bench(m.positions(j,1:2),[1220 820],520,c.cyan);
    flat([m.positions(j,1:2) 516],[1200 800 8],c.steel);
    direction = sign(m.inbound(j,1)*pitch-p.port(j,1));
    queue = p.port(j,1:2)+[direction*860 -660];
    bench(queue,[890 395],700,c.blue);
    for pos = -360:90:360
        flat([queue+[pos 0] 695],[58 365 10],c.steel);
    end
end
for j = 1:m.armCount
    mount(p.dispatch(j,:));
    ctr = p.dispatch(j,1:2);
    for side = [-1 1]
        bench(ctr+[950*side 0],[1220 820],700,c.cyan);
        flat([ctr+[950*side 0] 696],[1200 800 8],c.steel);
    end
    for feed = m.feedNames(j,:)
        xy = m.positions(m.names==feed,1:2);
        bench(xy,[640 740],700,c.blue);
        for h = -300:100:300
            flat([xy+[0 h] 695],[608 58 10],c.steel);
        end
    end
    bench(ctr+[0 -950],[5640 336],700,c.cyan);
    for x = -2600:200:2600
        flat([ctr+[x -950] 695],[90 306 10],c.steel);
    end
end
for label = ["RET" "HOLD"]
    bench(m.positions(m.names==label,1:2),[700 700],700,c.amber);
    flat([m.positions(m.names==label,1:2) 696],[680 680 8],c.steel);
end
B = B(1:n,:);
T = T(1:nt,:);

    function block(pos,dim,yaw,style)
        n = n+1;
        B(n,:) = [pos dim yaw style];
    end
    function flat(pos,dim,style)
        block(pos,dim,0,style);
    end
    function post(pos,lo,hi,radius,style)
        nt = nt+1;
        T(nt,:) = [pos lo pos hi radius style];
    end
    function mount(q)
        flat([q(1:2) 66],[530 530 120],c.ink);
        post(q(1:2),100,q(3),138,c.steel);
        post(q(1:2),q(3)-95,q(3),191,c.ink);
        post(q(1:2),292,426,147,c.amber);
    end
    function bench(xy,sizeXY,height,shade)
        flat([xy 25],[sizeXY+52 20],[154 181 191]);
        flat([xy (height-90)/2],[sizeXY-118 height-90],c.beam);
        flat([xy height-85],[sizeXY 72],shade);
        flat([xy height-29],[sizeXY 42],c.ink);
    end
end

function [B,T] = moving(p,f,c)
B = zeros(640,10);
T = zeros(720,10);
n = 0;
nt = 0;
m = p.map;
base = [m.rackBaseMm;p.port;p.dispatch];
nR = size(m.rackBaseMm,1);
for j = 1:size(f.fleet,1)
    v = f.fleet(j,1:2);
    col = c.yellow;
    accent = c.sea;
    if f.fleet(j,4)
        col = c.alert;
        accent = [255 204 50];
    end
    block([v+[33 -37] 24],[842 764 10],0,[110 145 156]);
    block([v 89],[580 540 121],0,c.ink);
    for s = [-1 1]
        block([v+[301*s 0] 125],[94 520 194],0,c.ink);
        block([v+[301*s 0] 198],[90 378 74],0,c.steel);
    end
    block([v 270],[730 660 157],0,col);
    block([v 373],[633 581 54],0,c.ink);
    block([v 412],[468 442 26],0,c.steel);
    for s = [-1 1]
        block([v+[0 332*s] 270],[474 12 64],0,c.ink);
        block([v+[0 341*s] 271],[306 10 31],0,accent);
        block([v+[285*s 0] 406],[32 435 20],0,accent);
    end
end
for i = find(isfinite(f.boxes(:,1))).'
    q = f.boxes(i,:);
    color = [222 143 65];
    if ismember(i,f.pending)
        color = c.alert;
    end
    block(q(1:3),p.size,q(4),color);
    block(q(1:3),[40 p.size(2)+2 p.size(3)+2],q(4),[255 211 143]);
    offset = 78*[cosd(q(4)) sind(q(4))];
    block(q(1:3)+[offset p.size(3)/2+2],[65 75 3],q(4),c.white);
end
arm = p.station.arm;
for j = 1:size(f.q,1)
    A = rap.armForward(arm,f.q(j,:));
    R = eye(3);
    body = c.amber;
    if j<=nR
        R(1,1) = m.facing(j);
        R(2,2) = m.facing(j);
    end
    if ~f.active(j,1)
        body = [232 171 89];
    end
    led = c.sea;
    if f.active(j,2)
        led = c.yellow;
    end
    for k = 1:numel(arm.capsules)
        a = arm.capsules(k);
        X = A(:,:,1+a.frame);
        points = ([a.aMm;a.bMm]*X(1:3,1:3).'+X(1:3,4).')*R+base(j,:);
        u = points(1,:);
        v = points(2,:);
        r = a.radiusMm;
        unit = (v-u)/norm(v-u);
        if k==3 || k==5
            tube(u,v,r,body);
            tube(u,u+unit*(1.12*r),r*1.07,c.ink);
            tube(v,v-unit*(1.12*r),r*1.07,c.ink);
            tube(u+unit*1.2*r,u+unit*1.57*r,r*1.02,c.white);
        else
            tube(u-0.48*r*unit,v+0.48*r*unit,r,c.ink);
            tube(u-0.19*r*unit,v+0.19*r*unit,r*1.035,body);
            tube(v+0.49*r*unit,v+0.59*r*unit,r*0.75,c.steel);
            tube(v+0.59*r*unit,v+0.61*r*unit,r*0.38,led);
        end
    end
    point = A(1:3,4,end).'*R+base(j,:);
    normal = A(1:3,3,end).'*R;
    d = sum(p.station.tool(:,1));
    if j>nR
        d = p.robot.toolMm(3);
    end
    tube(point,point+(d-30)*normal,42,c.steel);
    tube(point+(d-38)*normal,point+d*normal,72,c.ink);
end
B = B(1:n,:);
T = T(1:nt,:);

    function block(pos,dim,yaw,col)
        n = n+1;
        B(n,:) = [pos dim yaw col];
    end
    function tube(u,v,r,col)
        nt = nt+1;
        T(nt,:) = [u v r col];
    end
end

function [V,F,C] = meshData(B,T)
% One indexed batch per refresh. All normals and light are in world space.
nc = size(B,1);
nt = size(T,1);
unit = [-1 -1 -1;1 -1 -1;1 1 -1;-1 1 -1;-1 -1 1;1 -1 1;1 1 1;-1 1 1]/2;
faces = [4 3 2 1;5 6 7 8;1 2 6 5;2 3 7 6;3 4 8 7;4 1 5 8];
a = repmat(B,8,1);
delta = repelem(unit,nc,1).*a(:,4:6);
s = sind(a(:,7));
c = cosd(a(:,7));
V = a(:,1:3)+[delta(:,1).*c-delta(:,2).*s delta(:,1).*s+delta(:,2).*c delta(:,3)];
F = repelem((faces-1)*nc,nc,1)+repmat((1:nc).',6,1);
C = repmat(B(:,8:10),6,1);
ring = 12;
z = T(:,4:6)-T(:,1:3);
z = z./vecnorm(z,2,2);
ref = repmat([0 0 1],nt,1);
ref(abs(z(:,3))>0.9,:) = repmat([1 0 0],nnz(abs(z(:,3))>0.9),1);
u = cross(z,ref,2);
u = u./vecnorm(u,2,2);
v = cross(z,u,2);
phi = repelem((0:ring-1).'*(360/ring),nt,1);
P = repmat(T(:,7),ring,1).*(repmat(u,ring,1).*cosd(phi)+repmat(v,ring,1).*sind(phi));
w = size(V,1);
V = [V;repmat(T(:,1:3),ring,1)+P;repmat(T(:,4:6),ring,1)+P];
i = (1:ring).';
j = [i(2:end);1];
sides = [i j j+ring i+ring];
ii = (2:ring-1).';
ends = [ones(size(ii)) ii+1 ii ii];
indices = [sides;ends;ends(:,[1 3 2 2])+ring];
F = [F;w+repelem((indices-1)*nt,nt,1)+repmat((1:nt).',size(indices,1),1)];
C = [C;repmat(T(:,8:10),size(indices,1),1)];
N = cross(V(F(:,2),:)-V(F(:,1),:),V(F(:,3),:)-V(F(:,1),:),2);
N = N./vecnorm(N,2,2);
light = max(0,N*[-0.40;-0.52;0.75]);
fill = 0.61+0.09*N(:,3)+0.43*light+0.08*max(0,N*[0.8;0.36;0.42]);
C = min(1,C.*fill/255);
assert(all(isfinite(C),'all') && all(isfinite(V),'all'),'film:OrbitMesh','Degenerate scene geometry.');
end
