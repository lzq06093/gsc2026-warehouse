function folder = film_recall()
%FILM_RECALL Render synthetic case H with a fixed orthographic camera.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
s = rap.recallStation();
[boxes,actions,target] = exampleH(root,s);
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"recall-H-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
fig = figure('Visible','off','Units','pixels','Position',[20 20 1600 1200], ...
    'Color',[0.935 0.953 0.973],'InvertHardcopy','off','MenuBar','none','ToolBar','none');
cleanup = onCleanup(@() close(fig));
set(fig,'PaperUnits','inches','PaperPosition',[0 0 16 12],'PaperSize',[16 12]);
[ax,h] = station(fig,s,boxes,target);
file = fullfile(folder,'recall_H.mp4');
writer = VideoWriter(file,'MPEG-4');
writer.Quality = 95;
writer.FrameRate = 30;
open(writer);
closer = onCleanup(@() close(writer));
labels = ["Move box 03 to temporary storage" "Retrieve box 01" ...
    "Box 03 cannot fit on A   /   Return home" "Exchange pallets   /   Illustrative motion" ...
    "Place box 03 on pallet B" "Return home" "Pallet B closed   /   One extra pallet"];
ids = [3 1 0 0 3 0 0];
for i = 1:7
    act = actions(i);
    id = ids(i);
    h.title.String = labels(i);
    h.number.String = sprintf('%02d    /    07',i);
    for j = 1:7
        color = [0.76 0.81 0.86];
        if j < i || i == 7
            color = [0.02 0.55 0.52];
        elseif j == i
            color = [0.99 0.49 0.09];
        end
        h.progress(j).FaceColor = color;
    end
    if i == 3
        h.box(target).Visible = 'off';
        h.band(target).Visible = 'off';
    end
    if act.kind == "NewPallet"
        assert(isequal(actions(i-1).plan.endDeg,s.homeDeg));
        original = {h.deck.Vertices};
        for frame = 1:96
            t = (1-cos(pi*frame/96))/2;
            offset = [1550*t 0 0];
            for j = 1:3
                h.deck(j).Vertices = original{j}+offset;
                h.fresh(j).Vertices = original{j}+offset-[1550 0 0];
            end
            positionBox(h,2,center(boxes(2,:)+[offset 0 0 0]));
            pixels = print(fig,'-RGBImage','-r100');
            writeVideo(writer,pixels);
        end
        holdFrame(writer,pixels,folder,"03_empty_B",28);
    elseif act.kind == "Close"
        pixels = print(fig,'-RGBImage','-r100');
        holdFrame(writer,pixels,folder,"04_closed",54);
    else
        if id
            assert(endsWith(act.boxId,sprintf('-%03d',id)) && isequal(boxes(id,:),act.fromMm));
            dims = act.fromMm(4:6);
            if mod(act.plan.yawDeg(1),180) ~= 0
                dims = dims([2 1 3]);
            end
        end
        for leg = 1:numel(act.plan.legs)
            part = act.plan.legs(leg);
            if id
                pathDeg = interpolate(s,part,act.plan.yawDeg(1+(leg > 3)),leg);
            else
                assert(act.kind == "Home" && part.kind == "joint");
                pathDeg = interpolate(s,part,0,7);
            end
            geometry = struct('baseMm',s.baseMm,'toolMm',s.toolMm,'loadMm',zeros(0,3), ...
                'loadOffsetMm',[0 0],'loadYawDeg',0,'obstacles',zeros(0,6));
            if part.loaded
                geometry.loadMm = dims;
            end
            for frame = 1:size(pathDeg,1)
                shape = rap.armShapes(s.arm,pathDeg(frame,:),geometry);
                for link = 1:8
                    [x,y,z] = capsule(shape.capsules(link));
                    set(h.links(link),'XData',x,'YData',y,'ZData',z);
                end
                h.tool.Vertices = vertices(shape.held(1,:));
                if id
                    if part.loaded
                        at = shape.held(2,:);
                    elseif leg < 3
                        at = center(act.fromMm);
                    else
                        at = center(act.toMm);
                    end
                    positionBox(h,id,at);
                end
                pixels = print(fig,'-RGBImage','-r100');
                assert(isequal(size(pixels),[1200 1600 3]));
                writeVideo(writer,pixels);
                if i == 1 && leg == 1 && frame == 1
                    holdFrame(writer,pixels,folder,"01_start",36);
                end
            end
        end
        if id
            boxes(id,:) = act.toMm;
        end
        if i == 2
            holdFrame(writer,pixels,folder,"02_retrieved",36);
        else
            for j = 1:12
                writeVideo(writer,pixels);
            end
        end
    end
    fprintf('Step %d complete. %s.\n',i,act.kind);
end
clear closer
clip = VideoReader(file);
assert(clip.Width == 1600 && clip.Height == 1200 && abs(clip.FrameRate-30) < 1e-6);
assert(clip.Duration >= 15 && clip.Duration <= 35);
count = 0;
while hasFrame(clip)
    image = readFrame(clip);
    count = count+1;
    scene = image(170:1050,100:1500,:);
    assert(nnz(any(scene < 170,3)) > 15000 && nnz(all(scene > 210,3)) > 50000);
end
assert(count == 3*(44+8+9+46+9+8)+2*54+96+36+36+28+54+4*12);
fprintf('Decoded %d frames at %.3f fps, duration %.3f s.\n',count,clip.FrameRate,clip.Duration);
end

function [rows,actions,target] = exampleH(root,s)
data = jsondecode(fileread(fullfile(root,'tests','fixtures','run_expected.json'),Encoding="UTF-8"));
ref = data.fixed(8);
target = ref.requests(1);
rows = ref.rows(:,1:6);
key = "SYN";
input = struct('orderId',key,'destination',key,'boxCount',3,'firstBox',1,'articles',key, ...
    'articleIndex',ones(3,1),'dimensionsMm',rows(:,4:6),'weightKg',ref.rows(:,7));
order = rap.makeOrder(input,key,1,0.03);
ids = [order.boxes.boxId];
pid = "SYN-P01";
for k = 1:3
    poses(k) = struct('boxId',ids(k),'palletId',pid,'sequence',k,'xyzMm',rows(k,1:3),'rotationDeg',0);
end
deck = struct('palletId',pid,'orderId',key,'state',"Closed",'boxIds',ids, ...
    'totalWeightKg',sum(ref.rows(:,7)),'topMm',max(rows(:,3)+rows(:,6)));
L = rap.makeLedger(order,struct('placements',poses,'pallets',deck));
L = rap.applyEvent(L,struct('eventId',"ev-000001",'timeS',0,'type',"RecallRequest", ...
    'payload',struct('boxId',ids(target))));
[~,actions] = rap.runRecall(s,L);
assert(isequal([actions.kind],["Buffer" "Extract" "Home" "NewPallet" "PlaceBack" "Home" "Close"]));
end

function q = interpolate(s,leg,yaw,k)
frames = [44 8 9 46 9 8 54];
n = frames(k);
p = leg.qDeg;
q = zeros(n,6);
if leg.kind == "joint"
    % Allocate time by the largest capsule endpoint displacement per segment.
    for j = 1:size(p,1)
        forward = rap.armForward(s.arm,p(j,:));
        points(:,:,j) = squeeze(forward(1:3,4,:));
    end
    distance = reshape(max(sqrt(sum(diff(points,1,3).^2,1)),[],2),1,[]);
    distance = max(distance,1);
    count = ones(size(distance));
    for j = 1:n-1-numel(count)
        [~,idx] = max(distance./count);
        count(idx) = count(idx)+1;
    end
    q(1,:) = p(1,:);
    offset = 1;
    for j = 1:numel(count)
        u = (1:count(j)).'/count(j);
        t = 0.5-0.5*cos(pi*u);
        q(offset+(1:count(j)),:) = p(j,:)+t.*(p(j+1,:)-p(j,:));
        offset = offset+count(j);
    end
else
    A = rap.armForward(s.arm,p(1,:));
    B = rap.armForward(s.arm,p(end,:));
    for j = 2:n-1
        t = 0.5-0.5*cos(pi*(j-1)/(n-1));
        pos = s.baseMm+((1-t)*A(1:3,4,7)+t*B(1:3,4,7)).';
        q(j,:) = rap.armPosture(s,pos,yaw);
    end
end
q(1,:) = p(1,:);
q(end,:) = p(end,:);
end

function holdFrame(writer,pixels,folder,name,n)
imwrite(pixels,fullfile(folder,name+".png"));
for i = 1:n
    writeVideo(writer,pixels);
end
end

function [ax,h] = station(fig,s,boxes,target)
ink = [0.06 0.15 0.24];
muted = [0.27 0.38 0.50];
teal = [0.02 0.55 0.52];
amber = [1 0.54 0.095];
steel = [0.49 0.68 0.83];
ax = axes('Parent',fig,'Position',[0.01 0.176 0.98 0.699],'Visible','off', ...
    'DataAspectRatio',[1 1 1],'Projection','orthographic','Clipping','off');
hold(ax,'on');
for i = 1:5
    block = s.fixedMm(i,:);
    % Separate coincident display faces without moving the contact surface.
    if i < 5
        block(6) = block(6)-2;
    end
    paint = [0.18 0.29 0.39];
    if i == 5
        paint = [0.24 0.36 0.46];
    end
    base = prism(ax,center(block),paint);
    if i < 5
        edge = [0.64 0.75 0.84];
        if i == 1
            edge = [0.29 0.58 0.78];
        elseif i == 4
            edge = teal;
        end
        lip = prism(ax,center([block(1:2) -43 block(4:5) 42]),edge);
        face = prism(ax,center([block(1:2)+24 -10 block(4:5)-48 10]),[0.81 0.87 0.92]);
        if i == 1
            h.deck = [base lip face];
            for j = 1:3
                h.fresh(j) = copyobj(h.deck(j),ax);
                h.fresh(j).Vertices = h.deck(j).Vertices-[1550 0 0];
                h.fresh(j).Visible = 'on';
            end
            h.fresh(2).FaceColor = teal;
        end
    end
end
for j = 1:3
    color = steel;
    if j == target
        color = amber;
    end
    h.box(j) = prism(ax,center(boxes(j,:)),color);
    h.band(j) = prism(ax,center(boxes(j,:)),min(1,color+0.19));
    positionBox(h,j,center(boxes(j,:)));
end
h.tool = prism(ax,[0 0 0 s.toolMm 0],teal);
for i = 1:8
    color = [0.09 0.42 0.65];
    if ismember(i,[1 2 4 6 8])
        color = ink;
    end
    h.links(i) = surf(ax,zeros(2),zeros(2),zeros(2),'FaceColor',color, ...
        'EdgeColor','none','FaceLighting','gouraud','AmbientStrength',0.42, ...
        'DiffuseStrength',0.58,'SpecularStrength',0.21);
end
set(ax,'XLim',[-1550 2180],'YLim',[-1940 1050],'ZLim',[-250 2880]);
look = [480 -420 745];
dir = [cosd(29)*cosd(30) sind(29)*cosd(30) sind(30)];
set(ax,'CameraTarget',look,'CameraPosition',look+20000*dir, ...
    'CameraUpVector',[0 0 1],'CameraViewAngle',10.6);
camlight(ax,'headlight');
camlight(ax,-47,38);
label(fig,[0.042 0.925 0.72 0.055],'UR20    /    SYNTHETIC RECALL     +     CASE H',14,muted,'bold','left');
h.title = label(fig,[0.042 0.864 0.75 0.070],' ',28,ink,'bold','left');
h.number = label(fig,[0.78 0.875 0.178 0.068],' ',23,ink,'bold','right');
for j = 1:7
    h.progress(j) = annotation(fig,'rectangle',[0.045+(j-1)*0.131 0.093 0.124 0.007], ...
        'FaceColor',muted,'EdgeColor','none');
end
colors = [amber;steel;teal];
names = ["Requested box" "Other boxes" "Suction tool"];
for i = 1:3
    x = 0.045+(i-1)*0.226;
    annotation(fig,'rectangle',[x 0.044 0.014 0.018],'FaceColor',colors(i,:),'EdgeColor','none');
    label(fig,[x+0.02 0.024 0.205 0.058],names(i),14,ink,'normal','left');
end
label(fig,[0.713 0.024 0.245 0.058],'Illustrative pallet exchange',13,muted,'normal','right');
end

function h = label(fig,pos,message,pt,color,weight,alignment)
h = annotation(fig,'textbox',pos,'String',message,'FontName','Arial','FontSize',pt, ...
    'FontWeight',weight,'EdgeColor','none','Color',color,'HorizontalAlignment',alignment, ...
    'Interpreter','none','VerticalAlignment','middle','FitBoxToText','off');
end

function positionBox(h,id,b)
h.box(id).Vertices = vertices(b);
strap = b;
strap(4:6) = [b(4)+1 34 b(6)+1];
h.band(id).Vertices = vertices(strap);
end

function b = center(row)
b = [row(1:3)+row(4:6)/2 row(4:6) 0];
end

function v = vertices(b)
corners = [-1 -1;1 -1;1 1;-1 1].*b(4:5)/2;
xy = corners*[cosd(b(7)) sind(b(7));-sind(b(7)) cosd(b(7))];
v = [xy -ones(4,1)*b(6)/2;xy ones(4,1)*b(6)/2]+b(1:3);
end

function h = prism(ax,b,color)
faces = [4 3 2 1;5 6 7 8;1 2 6 5;2 3 7 6;3 4 8 7;4 1 5 8];
h = patch(ax,'Vertices',vertices(b),'Faces',faces,'FaceColor',color,'FaceLighting','flat', ...
    'EdgeColor',0.62*color,'LineWidth',0.85,'AmbientStrength',0.58, ...
    'DiffuseStrength',0.42,'SpecularStrength',0.025);
end

function [x,y,z] = capsule(cap)
v = cap.bMm-cap.aMm;
n = v/norm(v);
[~,k] = min(abs(n));
axes = eye(3);
u = cross(n,axes(k,:));
u = u/norm(u);
w = cross(n,u);
theta = 0:9:360;
phi = [(-90:9:0) (0:9:90)].';
height = cap.radiusMm*sind(phi)+[zeros(11,1);ones(11,1)*norm(v)];
radial = cap.radiusMm*cosd(phi);
xyz = zeros(numel(phi),numel(theta),3);
for j = 1:3
    xyz(:,:,j) = cap.aMm(j)+height*n(j)+radial*(u(j)*cosd(theta)+w(j)*sind(theta));
end
x = xyz(:,:,1);
y = xyz(:,:,2);
z = xyz(:,:,3);
end
