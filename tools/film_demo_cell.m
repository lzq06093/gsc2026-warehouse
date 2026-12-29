function [draw,fig,t,points,info] = film_demo_cell(folder)
%FILM_DEMO_CELL Animate a checked two-carton recovery with measured joint samples.
% Input is the private shot directory. Return a frame callback, figure,
% sampled model seconds, still indices and a trajectory record. Reject an
% inconsistent ledger, joint sample, sensor sequence or grasp pose.
root = fileparts(fileparts(mfilename('fullpath')));
x = jsondecode(fileread(fullfile(root,'tests','fixtures','walkthrough.json'),Encoding="UTF-8"));
s = rap.recallStation();
o = rap.gate4Order(x.pallet.boxes,1);
decks = rap.pilotDecks(o,rap.packOrder(o,[1 2]));
ledger = rap.repairLedger(o,decks{1},1);
[c,steps] = rap.runRecall(s,ledger);
[a,issues] = rap.auditRecall(s,ledger,steps,c.ledger);
assert(isempty(issues) && a.poses>0 && isequal([steps.kind],reshape(string(x.pallet.actions),1,[])), ...
    'film:Workcell','Invalid handling plan.');
T = rap.cellTable(s,steps);
home = pwd;
restore = onCleanup(@() cd(home));
work = fullfile(folder,'control');
rap.claimAnalysisOutput(work);
cd(work);
[signals,~] = rap.simCell(T,struct('folder',string(pwd)));
clear restore
loops = rap.cellLoop(T);
err = max(abs(signals(:,10:15)-loops(:,10:15)),[],'all');
r = rap.cellReport(T,signals);
assert(isequal(signals(:,[1 2 22]),loops(:,[1 2 22])) && err<=1e-9 && r.outcome=="done" && ...
    r.grips==3 && r.releases==3,'film:Workcell','Control trace mismatch.');
on = find(diff(signals(:,22))>0)+1;
off = find(diff(signals(:,22))<0)+1;
assert(all(on<off) && all(off(1:end-1)<on(2:end)) && ...
    isequal(T.step(signals(on,1)),(1:3).'),'film:Workcell','Unexpected pickup sequence.');
p = rap.cellTiming();
[grips,gaps,placed,turns] = references(s,steps,signals,on,off,x.pallet.lifts);
assert(all(gaps<1),'film:Workcell','Endpoint drift over 1 mm.');
samples = [round(linspace(1,r.samples+1,690)) repmat(r.samples+1,1,30)];
t = (samples-1)*p.stepS;
points = unique([1 720 round(linspace(1,720,9)) ...
    1+round(689*(([on;off;(on+off)/2].'-1)/r.samples))]);
[fig,h] = build(s);
draw = @update;
info = struct('source',"Simulink two-carton walkthrough",'labels',[steps.kind],'poses',a.poses, ...
    'grips',r.grips,'gripS',(on-1)*p.stepS,'releaseS',(off-1)*p.stepS,'ticks',r.samples, ...
    'durationS',r.timeS,'turnDeg',turns,'endpointErrorMm',gaps,'jointDeltaDeg',err,'stepS',p.stepS);
    function update(frame)
        k = samples(frame);
        q = signals(k,10:15);
        F = transforms(s,q);
        flange = F(:,:,7);
        for link = 1:numel(s.arm.capsules)
            cap = s.arm.capsules(link);
            frameT = F(:,:,cap.frame+1);
            start = frameT*[cap.aMm 1].';
            finish = frameT*[cap.bMm 1].';
            [px,py,pz] = shell(start(1:3).',finish(1:3).',cap.radiusMm);
            set(h.links(link),'XData',px,'YData',py,'ZData',pz);
        end
        tool = flange;
        tool(1:3,4) = flange(1:3,4)+flange(1:3,3)*s.toolMm(3)/2;
        h.tool.Vertices = corners(tool,s.toolMm);
        state = x.pallet.rows(:,1:6);
        touched = find(k>=on & k<off,1);
        for j = 1:2
            pose = rest(state(j,:));
            done = find(k>=off & x.pallet.lifts(:)==j,1,'last');
            if ~isempty(done)
                pose = placed(:,:,done);
            end
            if ~isempty(touched) && x.pallet.lifts(touched)==j
                pose = flange*grips(:,:,touched);
            end
            h.body(j).Vertices = corners(pose,state(j,4:6));
            h.band(j).Vertices = corners(pose,state(j,4:6).*[1 0 1]+[1 31 1]);
        end
        % The extracted box leaves the return tray after the arm withdraws.
        idx = T.step(min(signals(k,1),numel(T.step)));
        if idx>2
            h.body(1).Visible = 'off';
            h.band(1).Visible = 'off';
        end
        if k==r.samples+1
            idx = 5;
        end
        caption(h,idx,t(frame),frame/numel(samples),signals(k,22),flange);
    end
end

function F = transforms(s,q)
F = rap.armForward(s.arm,q);
F(1:3,4,:) = F(1:3,4,:)+s.baseMm.';
end

function [G,gap,placed,turns] = references(s,steps,signals,on,off,lifts)
% A rigid hand-to-carton transform is acquired only after the sensor confirms.
G = zeros(4,4,numel(on));
gap = zeros(1,numel(on));
placed = G;
turns = gap;
for j = 1:numel(on)
    pick = transforms(s,signals(on(j),10:15));
    drop = transforms(s,signals(off(j),10:15));
    from = rest(steps(j).fromMm);
    prev = find(lifts(1:j-1)==lifts(j),1,'last');
    if ~isempty(prev)
        from = placed(:,:,prev);
    end
    G(:,:,j) = pick(:,:,7)\from;
    last = drop(:,:,7)*G(:,:,j);
    expected = rest(steps(j).toMm);
    yaw = diff(steps(j).plan.yawDeg);
    turns(j) = yaw;
    change = [cosd(yaw) -sind(yaw) 0;sind(yaw) cosd(yaw) 0;0 0 1];
    expected(1:3,1:3) = change*from(1:3,1:3);
    placed(:,:,j) = expected;
    gap(j) = norm(last(1:3,4)-expected(1:3,4));
    assert(norm(last(1:3,1:3)-expected(1:3,1:3),'fro')<0.005,'film:Workcell','Rotation drift at release.');
end
end

function T = rest(r)
T = eye(4);
T(1:3,4) = (r(1:3)+r(4:6)/2).';
end

function v = corners(T,sizeMm)
base = [-1 -1 -1;1 -1 -1;1 1 -1;-1 1 -1;-1 -1 1;1 -1 1;1 1 1;-1 1 1].*sizeMm/2;
v = base*T(1:3,1:3).'+T(1:3,4).';
end

function [fig,h] = build(s)
ink = [15 39 59]/255;
white = [1 1 1];
mint = [99 230 202]/255;
fig = figure('Visible','off','Color',[241 246 250]/255,'Units','pixels','Position',[10 10 1920 1080], ...
    'PaperUnits','inches','PaperSize',[19.2 10.8],'PaperPosition',[0 0 19.2 10.8], ...
    'InvertHardcopy','off','ToolBar','none','MenuBar','none');
bg = axes(fig,'Position',[0 0 1 1],'XLim',[0 1920],'YLim',[0 1080],'Visible','off','NextPlot','add');
patch(bg,[1300 1920 1920 1300],[0 0 1080 1080],ink,'EdgeColor','none');
label(bg,58,1019,"UR20      /      SYNTHETIC RECALL",17,[0.10 0.43 0.50]);
label(bg,56,951,"Recover a blocked carton",32,ink);
label(bg,58,67,"01   Requested",16,[0.68 0.29 0.04]);
label(bg,363,67,"02   Retained",16,[0.10 0.37 0.55]);
label(bg,725,67,"Tool and link geometry is simplified",14,[0.29 0.41 0.53]);
label(bg,1360,1008,"SIMULINK     /     WORKCELL",15,mint);
h.timer = label(bg,1354,920,"",38,white);
line(bg,[1360 1856],[858 858],'Color',[0.24 0.39 0.50],'LineWidth',1.7);
labels = ["Buffer carton 02" "Retrieve carton 01" "Place carton 02 back" "Return to home pose" "Close the pallet"];
for j = 1:numel(labels)
    y = 783-(j-1)*83;
    h.mark(j) = line(bg,1371,y,'Marker','o','MarkerSize',12,'MarkerFaceColor',ink,'Color',mint);
    h.step(j) = label(bg,1410,y,labels(j),19,white);
end
line(bg,[1360 1856],[383 383],'Color',[0.24 0.39 0.50],'LineWidth',1.7);
label(bg,1360,318,"VACUUM SENSOR",13,mint);
h.valve = label(bg,1360,266,"",20,white);
label(bg,1360,188,"FLANGE POSITION   /   mm",13,mint);
h.point = label(bg,1360,136,"",17,white);
line(bg,[1362 1856],[58 58],'LineWidth',4,'Color',[0.24 0.39 0.50]);
h.bar = line(bg,[1362 1362],[58 58],'LineWidth',4,'Color',mint);
ax = axes(fig,'Units','pixels','Position',[15 85 1280 810],'NextPlot','add','Visible','off', ...
    'DataAspectRatio',[1 1 1],'Projection','orthographic','SortMethod','depth');
% The final obstacle is the floor. Use the figure background for that plane.
for i = 1:size(s.fixedMm,1)-1
    r = s.fixedMm(i,:);
    color = [0.38 0.53 0.64];
    if i==5
        color = [0.18 0.30 0.39];
    end
    mat = r;
    mat(1:2) = mat(1:2)-[32 18];
    mat(3) = s.fixedMm(end,3)+s.fixedMm(end,6);
    mat(6) = 2;
    prism(ax,rest(mat),mat(4:6),[0.79 0.85 0.89]);
    prism(ax,rest(r),r(4:6),color);
    if i<5
        rim = r;
        rim(3) = r(3)+r(6)-1;
        rim(6) = 2;
        prism(ax,rest(rim),rim(4:6),[0.72 0.82 0.88]);
    end
end
tints = [0.99 0.52 0.10;0.20 0.56 0.78];
for j = 1:2
    h.body(j) = prism(ax,eye(4),[1 1 1],tints(j,:));
    h.band(j) = prism(ax,eye(4),[1 1 1],min(1,tints(j,:)+0.18));
end
h.tool = prism(ax,eye(4),s.toolMm,[0 .62 .54]);
for j = 1:numel(s.arm.capsules)
    color = [0.12 0.49 0.71];
    if ismember(j,[1 2 4 6 8])
        color = [0.08 0.20 0.32];
    end
    h.links(j) = surf(ax,zeros(2),zeros(2),zeros(2),'FaceColor',color, ...
        'EdgeColor','none','FaceLighting','gouraud','AmbientStrength',0.49, ...
        'DiffuseStrength',0.60,'SpecularStrength',0.15);
end
set(ax,'XLim',[-1550 2340],'YLim',[-2070 1040],'ZLim',[-250 3070]);
look = [306 -448 663];
dir = [cosd(26)*cosd(29) sind(26)*cosd(29) sind(29)];
set(ax,'CameraTarget',look,'CameraPosition',look+20000*dir, ...
    'CameraUpVector',[0 0 1],'CameraViewAngle',10.7);
camlight(ax,'headlight');
camlight(ax,-44,33);
end

function h = label(ax,x,y,txt,pt,ink)
h = text(ax,x,y,txt,'FontName','Arial','FontSize',pt,'Interpreter','none','Color',ink, ...
    'HorizontalAlignment','left','VerticalAlignment','middle','FontWeight','bold');
end

function caption(h,j,t,portion,sensor,flange)
mint = [99 230 202]/255;
h.timer.String = sprintf('%.2f s',t);
for i = 1:numel(h.mark)
    col = [0.63 0.74 0.81];
    h.mark(i).MarkerFaceColor = [15 39 59]/255;
    if i<j
        h.mark(i).MarkerFaceColor = mint;
    elseif i==j
        col = [1 1 1];
        h.mark(i).MarkerFaceColor = [1 0.63 0.17];
    end
    h.step(i).Color = col;
end
h.valve.String = "Released";
h.valve.Color = [1 1 1];
if sensor
    h.valve.String = "Grip confirmed";
    h.valve.Color = mint;
end
h.point.String = sprintf('X %d     Y %d     Z %d',round(flange(1:3,4)));
h.bar.XData = [1362 1362+494*portion];
end

function h = prism(ax,T,dims,color)
faces = [4 3 2 1;5 6 7 8;1 2 6 5;2 3 7 6;3 4 8 7;4 1 5 8];
h = patch(ax,'Vertices',corners(T,dims),'Faces',faces,'FaceColor',color,'FaceLighting','flat', ...
    'EdgeColor',0.67*color,'LineWidth',0.68,'AmbientStrength',0.57, ...
    'DiffuseStrength',0.43,'SpecularStrength',0.025);
end

function [x,y,z] = shell(first,last,radius)
v = last-first;
n = v/norm(v);
[~,k] = min(abs(n));
unit = eye(3);
u = cross(n,unit(k,:));
u = u/norm(u);
w = cross(n,u);
theta = 0:9:360;
phi = [(-90:9:0) (0:9:90)].';
height = radius*sind(phi)+[zeros(11,1);ones(11,1)*norm(v)];
radial = radius*cosd(phi);
xyz = zeros(numel(phi),numel(theta),3);
for j = 1:3
    xyz(:,:,j) = first(j)+height*n(j)+radial*(u(j)*cosd(theta)+w(j)*sind(theta));
end
x = xyz(:,:,1);
y = xyz(:,:,2);
z = xyz(:,:,3);
end
