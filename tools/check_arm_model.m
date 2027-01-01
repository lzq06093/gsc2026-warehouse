function [report,folder] = check_arm_model()
%CHECK_ARM_MODEL Compare three independent paths and inspect installed visuals.
root = fileparts(fileparts(mfilename('fullpath')));
oldPath = path;
restore = onCleanup(@() path(oldPath));
addpath(fullfile(root,'src'));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"arm-"+string(stamp)+"-JST");
if isfolder(folder) || isfile(folder)
    error('rap:FileExists','An arm report already exists.');
end
mkdir(folder);
fprintf('Output: %s\n',folder);
v = ver('robotics');
report = struct('timeJST',string(stamp),'matlab',string(version),'toolbox',"", ...
    'seed',20270106,'samples',1000,'positionLimitMm',1e-6,'elementLimit',1e-9);
if isempty(v) || ~license('test','Robotics_System_Toolbox')
    report.status = "not executed";
    saveReport(folder,report);
    return
end
report.toolbox = string(v(1).Name)+" "+string(v(1).Version);
arm = rap.armModel("UR20");
small = rap.armModel("UR10e");
tree = armTree(arm.name);
assert(all(cellfun(@(b) b.Mass == 0,tree.Bodies)));
assert(sum(cellfun(@(b) numel(b.Visuals),tree.Bodies)) == 3*numel(arm.capsules));
ros = rosChain();
builtinTree = loadrobot("universalUR10e",'DataFormat','row');
stream = RandStream('mrg32k3a','Seed',report.seed);
lo = arm.limitsDeg(:,1).';
span = diff(arm.limitsDeg,1,2).';
q = lo+rand(stream,report.samples,6).*span;
baseTurn = diag([-1 -1 1 1]);
deviation = zeros(8,2);
for i = 1:report.samples
    angle = deg2rad(q(i,:));
    T = rap.armForward(arm,q(i,:));
    for k = 1:6
        actual = getTransform(tree,angle,"dh"+k);
        deviation(k,:) = max(deviation(k,:),errorsIn(actual,T(:,:,k+1)));
    end
    deviation(7,:) = max(deviation(7,:),errorsIn(getTransform(ros,angle,"ros6"),T(:,:,7)));
    U = rap.armForward(small,q(i,:));
    actual = getTransform(builtinTree,angle,"tool0");
    deviation(8,:) = max(deviation(8,:),errorsIn(actual,baseTurn*U(:,:,7)));
end
report.a = comparison(max(deviation(1:6,:),[],1),report);
report.a.byFrame = deviation(1:6,:);
report.b = comparison(deviation(7,:),report);
report.c = comparison(deviation(8,:),report);
disp(deviation);
report.passed = report.a.passed && report.b.passed && report.c.passed;
report.status = "checked";
saveReport(folder,report);
if ~report.passed
    error('rap:ArmComparison','At least one model failed the fixed pose tolerance.');
end
renderTree(tree,fullfile(folder,'ur20_tree.png'));
report.visuals = visualCoverage(builtinTree,small,q,baseTurn);
saveReport(folder,report);
disp(jsonencode(report));
end

function out = comparison(row,r)
out = struct('maxPositionMm',row(1),'maxRotationElement',row(2), ...
    'passed',row(1) <= r.positionLimitMm && row(2) <= r.elementLimit);
end

function row = errorsIn(actual,expected)
row = [norm(1000*actual(1:3,4)-expected(1:3,4)) ...
    max(abs(actual(1:3,1:3)-expected(1:3,1:3)),[],'all')];
assert(all(isfinite(row)));
end

function tree = rosChain()
% Independent UR20 origins from Universal Robots default_kinematics.yaml.
% Keep the published decimal rotations and their small translation terms.
xyz = [0 0 0.2363;0 0 0;-0.862 0 0;-0.7287 0 0.201; ...
    0 -0.1593 -3.2672976162492252e-11;0 0.1543 -3.1647459019915597e-11];
rpy = [0 0 0;1.570796327 0 0;0 0 0;0 0 0;1.570796327 0 0;1.5707963265897931 pi pi];
tree = rigidBodyTree('DataFormat','row');
parent = tree.BaseName;
for k = 1:6
    body = rigidBody("ros"+k);
    body.Mass = 0;
    j = rigidBodyJoint("rosJoint"+k,"revolute");
    setFixedTransform(j,trvec2tform(xyz(k,:))*eul2tform(fliplr(rpy(k,:)),'ZYX'));
    body.Joint = j;
    addBody(tree,body,parent);
    parent = body.Name;
end
end

function result = visualCoverage(tree,arm,q,turn)
% Keep only per-body measurements. Never export the toolbox meshes.
result = struct('status',"not executed",'samples',0,'bodies',[]);
names = strings(1,0);
vertices = {};
try
    for i = 1:tree.NumBodies
        body = tree.Bodies{i};
        visuals = getVisual(body);
        if isempty(visuals)
            continue
        end
        local = zeros(0,3);
        for j = 1:numel(visuals)
            m = visuals(j);
            points = m.Triangulation.Points.*reshape(m.Scale,1,3);
            local = [local;transform(points,m.Tform)];
        end
        names(end+1) = string(body.Name);
        vertices{end+1} = local;
    end
catch ex
    result.diagnostic = string(ex.identifier);
    return
end
if isempty(names)
    return
end
peak = -inf(size(names));
sample = zeros(size(names));
for i = 1:size(q,1)
    F = rap.armForward(arm,q(i,:));
    for k = 1:numel(arm.capsules)
        cap = arm.capsules(k);
        ends = transform([cap.aMm;cap.bMm],F(:,:,cap.frame+1));
        a(k,:) = ends(1,:);
        delta(k,:) = ends(2,:)-ends(1,:);
    end
    for j = 1:numel(names)
        T = turn*getTransform(tree,deg2rad(q(i,:)),names(j));
        points = transform(vertices{j},T)*1000;
        excess = inf(size(points,1),1);
        for k = 1:numel(arm.capsules)
            d = points-a(k,:);
            v = delta(k,:);
            t = max(0,min(1,(d(:,1)*v(1)+d(:,2)*v(2)+d(:,3)*v(3))/sum(v.^2)));
            dist = sqrt(sum((d-t.*v).^2,2))-arm.capsules(k).radiusMm;
            excess = min(excess,dist);
        end
        worst = max(excess);
        if worst > peak(j)
            peak(j) = worst;
            sample(j) = i;
        end
    end
end
assert(all(isfinite(peak)));
for j = 1:numel(names)
    bodies(j) = struct('name',names(j),'vertices',size(vertices{j},1), ...
        'maxSignedMm',peak(j),'outsideMm',max(0,peak(j)),'sample',sample(j));
end
result.status = "checked";
result.samples = size(q,1);
result.bodies = bodies;
end

function out = transform(points,T)
out = points*T(1:3,1:3).'+T(1:3,4).';
end

function saveReport(folder,r)
fid = fopen(fullfile(folder,'check_arm_model.json'),'w','n','UTF-8');
assert(fid >= 0);
closer = onCleanup(@() fclose(fid));
fprintf(fid,'%s\n',jsonencode(r,'PrettyPrint',true));
end

function renderTree(tree,file)
fig = figure('Visible','off','Color','w','Units','pixels','Position',[50 50 1600 1200]);
closer = onCleanup(@() close(fig));
ax = axes('Parent',fig);
show(tree,deg2rad([0 -90 -90 -90 90 0]),'Parent',ax,'Frames','off','Visuals','on');
view(ax,33,21);
axis(ax,'equal');
set(ax,'XLim',[-0.25 1.15],'YLim',[-0.60 0.36],'ZLim',[-0.16 1.35], ...
    'DataAspectRatio',[1 1 1],'Position',[0.06 0.10 0.86 0.79], ...
    'FontName','Arial','FontSize',12,'GridAlpha',0.15,'Color',[0.975 0.985 0.99]);
grid(ax,'on');
xlabel(ax,'X (m)');
ylabel(ax,'Y (m)');
zlabel(ax,'Z (m)');
shapes = findobj(ax,'Type','patch');
set(shapes,'EdgeColor','none','FaceColor',[0.16 0.56 0.74],'FaceLighting','gouraud');
material(ax,'dull');
camlight(ax,'headlight');
camva(ax,1.30*camva(ax));
annotation(fig,'textbox',[0.055 0.91 0.90 0.06],'String','UR20   /   Kinematic model', ...
    'FontName','Arial','FontWeight','bold','FontSize',24,'Color',[0.06 0.16 0.27],'EdgeColor','none');
annotation(fig,'textbox',[0.055 0.02 0.91 0.045],'String', ...
    'DH frames   /   0, -90, -90, -90, 90, 0 deg       |       Eight approximate capsules', ...
    'FontName','Arial','FontSize',13,'Color',[0.15 0.30 0.42],'EdgeColor','none');
set(fig,'PaperUnits','inches','PaperPosition',[0 0 16 12],'PaperSize',[16 12]);
print(fig,file,'-dpng','-r100','-noui');
info = imfinfo(file);
assert(info.Width == 1600 && info.Height == 1200);
end
