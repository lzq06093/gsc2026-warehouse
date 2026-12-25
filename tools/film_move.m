function folder = film_move()
%FILM_MOVE Render the prescribed synthetic transfer A, outside the S1 suite.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
data = jsondecode(fileread(fullfile(root,'tests','fixtures','move_expected.json'),Encoding="UTF-8"));
item = data.fixed(1);
move = struct('fromMm',item.source(:).','toMm',item.dest(:).','weightKg',item.weight);
boxes = reshape(item.boxes,[],6);
s = rap.recallStation();
plan = rap.planMove(s,s.homeDeg,move,boxes);
assert(plan.accepted && isequal(plan.route,[0 1]),'Example A must pass before rendering.');
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"film-"+string(stamp)+"-JST");
if isfolder(folder) || isfile(folder)
    error('rap:FileExists','The output directory is already in use.');
end
mkdir(folder);
fprintf('Output: %s\n',folder);
obstacles = [s.fixedMm(1:end-1,:);boxes];
loadMm = move.fromMm(4:6);
if mod(plan.yawDeg(1),180) ~= 0
    loadMm = loadMm([2 1 3]);
end
limits = [-1500 -1900 -250;2150 1000 2550];
writer = VideoWriter(fullfile(folder,'move_A.mp4'),'MPEG-4');
writer.FrameRate = 30;
writer.Quality = 94;
open(writer);
closer = onCleanup(@() close(writer));
for k = 1:6
    leg = plan.legs(k);
    scene = struct('baseMm',s.baseMm,'toolMm',s.toolMm,'loadMm',zeros(0,3), ...
        'loadOffsetMm',[0 0],'loadYawDeg',0,'obstacles',obstacles);
    if leg.loaded
        scene.loadMm = loadMm;
    elseif k < 3
        scene.obstacles = [obstacles;move.fromMm];
    else
        scene.obstacles = [obstacles;move.toMm];
    end
    if leg.kind == "joint"
        q = jointSamples(s,leg.qDeg,scene.loadMm);
    else
        q = lineSamples(s,leg.qDeg,plan.yawDeg(1+(k > 3)));
    end
    fprintf('Leg %d %s: %d poses\n',k,leg.name,size(q,1));
    preview = ceil(size(q,1)/2);
    if k == 1 || k == 3 || k == 6
        preview = size(q,1);
    end
    for j = 1:size(q,1)
        if j == preview
            file = fullfile(folder,string(sprintf('%02d_',k))+leg.name+".png");
            rap.drawCell(file,s.arm,q(j,:),scene,limits);
            image = imread(file);
        else
            image = transientFrame(folder,s.arm,q(j,:),scene,limits);
        end
        writeVideo(writer,image);
    end
    % Short holds make the changes in grip state visible at playback speed.
    for j = 1:9
        writeVideo(writer,image);
    end
end
clear closer
clip = VideoReader(fullfile(folder,'move_A.mp4'));
assert(clip.Width == 1600 && clip.Height == 1200 && abs(clip.FrameRate-30) < 1e-6);
frames = 0;
while hasFrame(clip)
    pixels = readFrame(clip);
    assert(nnz(any(pixels < 190,3)) > 10000);
    frames = frames+1;
end
fprintf('Decoded %d frames at %.3f fps. Duration %.3f s.\n',frames,clip.FrameRate,clip.Duration);
end

function image = transientFrame(folder,arm,q,scene,limits)
file = string(tempname(folder))+".png";
rap.drawCell(file,arm,q,scene,limits);
cleaner = onCleanup(@() delete(file));
image = imread(file);
end

function q = jointSamples(s,path,loadMm)
A = -s.arm.aMm(2:3);
cap = s.arm.capsules(2);
rho = hypot(sum(A)+s.arm.dMm(5),norm(cap.bMm-cap.aMm));
sizes = [s.toolMm;loadMm];
w = max(hypot(sizes(:,1),sizes(:,2)))/2;
q = path(1,:);
for i = 2:size(path,1)
    v = path(i,:)-path(i-1,:);
    d = deg2rad(v);
    M = abs(d(1))*rho+abs(d(2))*A(1)+abs(d(2)+d(3))*A(2)+abs(d(1)-d(6))*w;
    count = max(1,ceil(M/60));
    q = [q;path(i-1,:)+(1:count).'/count.*v];
end
end

function q = lineSamples(s,path,yaw)
a = rap.armForward(s.arm,path(1,:));
b = rap.armForward(s.arm,path(end,:));
p = a(1:3,4,7).'+s.baseMm;
height = b(3,4,7)+s.baseMm(3);
count = max(1,ceil(abs(height-p(3))/60));
levels = linspace(p(3),height,count+1);
q = zeros(count+1,6);
for i = 1:numel(levels)
    q(i,:) = rap.armPosture(s,[p(1:2) levels(i)],yaw);
end
end
