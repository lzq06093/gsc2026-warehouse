function drawCell(file,arm,qDeg,cell,limitsMm)
%DRAWCELL Render the same capsule and prism geometry used by the distance queries.
%   Inputs - New PNG path, arm model, joint angles, cell and optional limits.
%   Outputs - No value. Writes a geometric workcell view.
%   Units - mm for lengths, degrees for joints or yaw and kg for masses.
%   Errors - Local identifiers include rap:ArmInput, rap:FileExists.
if nargin < 4 || ~((isstring(file) && isscalar(file) && ~ismissing(file)) || ...
        (ischar(file) && isrow(file))) || strlength(strip(string(file))) == 0
    error('rap:ArmInput','Expected a PNG path, arm, angle row and workcell.');
end
if nargin == 5 && (~isa(limitsMm,'double') || ~isreal(limitsMm) || ...
        ~isequal(size(limitsMm),[2 3]) || ~all(isfinite(limitsMm),'all') || ...
        any(limitsMm(1,:) >= limitsMm(2,:)))
    error('rap:ArmInput','Expected finite lower and upper XYZ bounds.');
end
file = string(file);
[parent,stem,ext] = fileparts(file);
if isfile(file) || isfolder(file)
    error('rap:FileExists','Refusing to overwrite a drawing.');
end
if strlength(stem) == 0 || ~strcmpi(ext,'.png') || (parent ~= "" && ~isfolder(parent))
    error('rap:ArmInput','Choose a PNG in an existing folder.');
end
s = rap.armShapes(arm,qDeg,cell);
fig = figure('Visible','off','Units','pixels','Position',[20 20 1600 1200],'Color','w');
closer = onCleanup(@() close(fig));
ax = axes('Parent',fig,'Position',[0.055 0.105 0.89 0.78]);
hold(ax,'on');
p = rap.config();
deck = p.palletSizeMm;
ink = [0.075 0.16 0.25];
metal = [0.12 0.44 0.67];
tool = [0.02 0.65 0.58];
loadColor = [1 0.60 0.17];
block = [0.52 0.62 0.72];
for i = 1:size(s.obstacles,1)
    b = s.obstacles(i,:);
    prism(ax,[b(1:3)+b(4:6)/2 b(4:6) 0],block);
end
% A deck obstacle may already provide the solid under this reference plane.
rim = [0 0;deck(1) 0;deck;0 deck(2);0 0];
if ~any(all(s.obstacles(:,1:2) == 0,2) & all(s.obstacles(:,4:5) == deck,2) & ...
        s.obstacles(:,3)+s.obstacles(:,6) == 0)
    patch(ax,rim(:,1),rim(:,2),zeros(5,1),[0.87 0.91 0.94],'EdgeColor','none');
end
plot3(ax,rim(:,1),rim(:,2),zeros(5,1),'Color',ink,'LineWidth',1.6);
prism(ax,s.held(1,:),tool);
if size(s.held,1) == 2
    prism(ax,s.held(2,:),loadColor);
end
for k = 1:numel(s.capsules)
    color = metal;
    if ismember(k,[1 2 6 7 8])
        color = [0.085 0.245 0.37];
    end
    shell(ax,s.capsules(k),color);
end
axis(ax,'tight');
axis(ax,'equal');
view(ax,-137,24);
grid(ax,'on');
set(ax,'DataAspectRatio',[1 1 1],'FontName','Arial','FontSize',11, ...
    'XColor',ink,'YColor',ink,'ZColor',ink,'Color',[0.97 0.98 0.99], ...
    'GridAlpha',0.13,'TickDir','out','Projection','orthographic');
if nargin == 5
    set(ax,'XLim',limitsMm(:,1).','YLim',limitsMm(:,2).','ZLim',limitsMm(:,3).');
    view(ax,105,27);
    target = mean(limitsMm,1);
    span = norm(diff(limitsMm,1,1));
    camera = [cosd(15)*cosd(27) sind(15)*cosd(27) sind(27)];
    set(ax,'CameraTarget',target,'CameraPosition',target+4*span*camera, ...
        'CameraUpVector',[0 0 1],'CameraViewAngle',12.8);
else
    camva(ax,camva(ax)*1.17);
end
xlabel(ax,'X (mm)');
ylabel(ax,'Y (mm)');
zlabel(ax,'Z (mm)');
camlight(ax,'headlight');
camlight(ax,62,40);
label(fig,[0.048 0.918 0.45 0.054],arm.name+"   /   Pallet frame",24,ink,'bold');
label(fig,[0.048 0.882 0.90 0.04], ...
    sprintf('Flange    X %.1f    Y %.1f    Z %.1f mm        Yaw %.1f deg',s.flangeMm,round(s.yawDeg,1)+0), ...
    14,[0.25 0.38 0.5],'normal');
names = ["Arm capsules" "Suction tool" "Obstacles" "Held box"];
colors = [metal;tool;block;loadColor];
for i = 1:2+size(s.held,1)
    x = 0.055+(i-1)*0.22;
    annotation(fig,'rectangle',[x 0.046 0.019 0.015],'FaceColor',colors(i,:),'EdgeColor','none');
    label(fig,[x+0.023 0.033 0.18 0.04],names(i),13,ink,'normal');
end
set(fig,'PaperUnits','inches','PaperPosition',[0 0 16 12],'PaperSize',[16 12]);
print(fig,file,'-dpng','-r100');
end

function shell(ax,cap,color)
v = cap.bMm-cap.aMm;
n = v/norm(v);
[~,k] = min(abs(n));
unit = eye(3);
u = cross(n,unit(k,:));
u = u/norm(u);
w = cross(n,u);
theta = 0:6:360;
phi = [(-90:6:0) (0:6:90)].';
r = cap.radiusMm;
z = r*sind(phi)+[zeros(16,1);ones(16,1)*norm(v)];
radial = r*cosd(phi);
xyz = zeros(numel(phi),numel(theta),3);
for i = 1:3
    xyz(:,:,i) = cap.aMm(i)+z*n(i)+radial*(u(i)*cosd(theta)+w(i)*sind(theta));
end
surf(ax,xyz(:,:,1),xyz(:,:,2),xyz(:,:,3),'EdgeColor','none','FaceColor',color, ...
    'FaceLighting','gouraud','AmbientStrength',0.45,'DiffuseStrength',0.52,'SpecularStrength',0.15);
end

function prism(ax,h,color)
corners = [-1 -1;1 -1;1 1;-1 1].*h(4:5)/2;
c = cosd(h(7));
s = sind(h(7));
xy = corners*[c s;-s c];
vertices = [xy -ones(4,1)*h(6)/2;xy ones(4,1)*h(6)/2]+h(1:3);
faces = [4 3 2 1;5 6 7 8;1 2 6 5;2 3 7 6;3 4 8 7;4 1 5 8];
patch(ax,'Vertices',vertices,'Faces',faces,'FaceColor',color,'FaceLighting','flat', ...
    'EdgeColor',0.60*color,'LineWidth',1,'AmbientStrength',0.58, ...
    'DiffuseStrength',0.4,'SpecularStrength',0);
end

function label(fig,pos,text,sz,color,weight)
annotation(fig,'textbox',pos,'String',text,'FontSize',sz,'FontName','Arial', ...
    'VerticalAlignment','middle','Color',color,'FontWeight',weight,'EdgeColor','none');
end
