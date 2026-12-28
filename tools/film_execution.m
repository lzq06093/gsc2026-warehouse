function [movie,info] = film_execution(work,folder,stills)
%FILM_EXECUTION Draw the archived route and measured Simulink centres at identical clocks.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@()path(old));
addpath(fullfile(root,'src'));
if nargin<2
    folder = fullfile(root,'out','film_v48');
end
if nargin<3
    stills = false;
end
if ~isfolder(folder)
    mkdir(folder);
end
work = char(work);
if isfile(fullfile(work,'g17.mat'))
    item = load(fullfile(work,'g17.mat'),'record');
    assert(item.record.stage=="S17" && item.record.name=="g17" && item.record.status=="passed");
    report = item.record.details;
else
    assert(stills,'film:Evidence','Only previews can use the isolated test run.');
    report = jsondecode(fileread(fullfile(work,'g17.json')));
end
in = fullfile(fileparts(fileparts(fileparts(work))),'warehouse-input');
[W,n] = rap.warehouseInput("g17",in);
G = rap.executionOrder(W);
m = rap.warehouseMap("islands");
p = G.timing;
z = rap.executionProgram(G,n,false);
grants = rap.executionGrants(G,rap.warehouseLoop(z));
e = report.variants(1);
assert(~e.slow && rap.executionHash(grants)==string(e.grantSha) && e.discreteMatch);
file = fullfile(work,'samples',string(e.poseSha)+".bin");
fid = fopen(file,'rb');
assert(fid>=0);
clean = onCleanup(@()fclose(fid));
bytes = fread(fid,Inf,'*int8');
clear clean
engine = java.security.MessageDigest.getInstance('SHA-256');
hash = lower(reshape(dec2hex(typecast(engine.digest(bytes),'uint8'),2).',1,[]));
assert(string(hash)==string(e.poseSha),'film:Evidence','Pose record changed.');
q = reshape(typecast(bytes,'double'),3*p.robots,[]).';
assert(size(q,1)==e.samples);
movie = string(fullfile(folder,'warehouse_timing.mp4'));
assert(~isfile(movie) && ~isfile(fullfile(folder,'frame_001.png')),'film:Exists','Use a new output directory.');
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
timer = tic;
fps = 30;
frames = 30*fps;
speed = 9;
ticks = 480*p.period+(0:frames-1)*speed*p.period/fps;
assert(all(ticks==round(ticks)));
arms = G.rows(:,1)>p.robots & G.rows(:,1)<=p.robots+p.stations;
pick = G.rows(:,2)==4;
operations = {G.rows(:,4)*p.period,grants(:,4)};
schedule = {G.rows(:,3)*p.period,grants(:,3)};
pos = {zeros(frames,p.robots*3),q(ticks+1,:)};
for r = 1:p.robots
    track = G.source.paths{r}-.5;
    next = diff(track);
    yaw = atan2(next(:,2),next(:,1));
    yaw(all(next==0,2)) = NaN;
    yaw = fillmissing([0;yaw],'previous');
    xy = interp1(0:size(track,1)-1,track,ticks/p.period,'linear');
    pos{1}(:,3*r-2:3*r) = [xy yaw(floor(ticks/p.period)+2)];
end
[fig,h] = artwork(m,p);
guard = onCleanup(@()close(fig));
frameset = unique([1 163 401 600 801 frames]);
snapshot = frameset;
if ~stills
    writer = VideoWriter(movie,'MPEG-4');
    writer.FrameRate = fps;
    writer.Quality = 97;
    open(writer);
    finish = onCleanup(@()close(writer));
    frameset = 1:frames;
end
for k = frameset
    t = ticks(k);
    sec = t/p.period;
    h.time.String = sprintf('%02d:%05.2f',floor(sec/60),mod(sec,60));
    h.progress.XData = [64 64+(k-1)/(frames-1)*1792];
    for j = 1:2
        data = pos{j};
        x = data(k,1:3:end);
        y = data(k,2:3:end);
        a = data(k,3:3:end);
        lo = max(1,k-18):k;
        for r = 1:p.robots
            h.trail(j,r).XData = h.x(j)+h.cell*data(lo,3*r-2);
            h.trail(j,r).YData = h.y-h.cell*data(lo,3*r-1);
            c = cos(a(r));
            s = sin(a(r));
            X = h.x(j)+h.cell*x(r);
            Y = h.y-h.cell*y(r);
            patchX = X+h.cell*(h.u*c-h.v*s);
            patchY = Y-h.cell*(h.u*s+h.v*c);
            set(h.bot(j,r),'XData',patchX,'YData',patchY);
            h.number(j,r).Position = [X Y 0];
            set(h.nose(j,r),'XData',X+h.cell*([.37 .37]*c-[-.19 .19]*s), ...
                'YData',Y-h.cell*([.37 .37]*s+[-.19 .19]*c));
        end
        complete = operations{j}<=t;
        executing = ~complete & schedule{j}<=t;
        h.count(j).String = sprintf('%03d',nnz(pick & complete));
        h.arms(j).String = sprintf('%03d',nnz(arms & complete));
        name = "STANDBY";
        active = find(executing & G.rows(:,1)==1,1);
        if ~isempty(active)
            name = upper(G.names(G.rows(active,2)));
        end
        h.status(j).String = name;
    end
    frame = print(fig,'-RGBImage','-r100');
    assert(isequal(size(frame),[1080 1920 3]));
    if ismember(k,snapshot)
        imwrite(frame,fullfile(folder,sprintf('frame_%03d.png',k)));
    end
    if ~stills
        writeVideo(writer,frame);
    end
    if mod(k,90)==0
        fprintf('E7 frame %d of %d, elapsed %.2f s\n',k,frames,toc(timer));
    end
end
info = struct('frames',numel(frameset),'elapsedSeconds',toc(timer));
if ~stills
    clear finish
    info = check_film(movie,frames,fps,stamp,timer);
end
end

function [fig,h] = artwork(m,p)
bg = [11 20 32]/255;
paper = [234 243 253]/255;
muted = [156 179 202]/255;
grid = [40 57 77]/255;
pad = [18 32 50]/255;
ink = [8 17 26]/255;
accent = [71 219 206;255 169 96]/255;
highlight = [255 230 107]/255;
fig = figure('Visible','off','Color',bg,'Units','pixels','Position',[10 10 1920 1080], ...
    'PaperUnits','inches','InvertHardcopy','off','PaperSize',[19.2 10.8], ...
    'PaperPosition',[0 0 19.2 10.8],'Resize','off');
ax = axes(fig,'Position',[0 0 1 1],'Units','normalized','Color',bg,'Visible','off', ...
    'XLim',[0 1920],'YLim',[0 1080],'YDir','reverse','Clipping','off');
hold(ax,'on');
txt(63,49,'E7    /    WAREHOUSE EXECUTION                                         GATE 3   /   ARCHIVED SCENE 17',13,muted,'left','bold');
txt(60,113,'One schedule, two motion models',34,paper,'left','bold');
txt(1856,48,'ELAPSED   /   9x PLAYBACK',13,muted,'right','bold');
h.time = txt(1857,111,'00:00.00',33,paper,'right','bold');
h.time.FontName = 'Consolas';
plot(ax,[64 1856],[168 168],'Color',grid,'LineWidth',2);
h.progress = plot(ax,[64 64],[168 168],'Color',accent(1,:),'LineWidth',2);
h.x = [79 1005];
h.cell = 38;
h.y = 827;
h.u = [-1 1 1 -1]*p.lengthM/2;
h.v = [-1 -1 1 1]*p.widthM/2;
labels = ["Grid plan" "Simulink"];
tag = ["CONSTANT SPEED" "ACCELERATION  /  TURNS  /  LAG"];
for j = 1:2
    x0 = h.x(j);
    right = x0+h.cell*m.width;
    tile(x0-16,198,right+16,951,pad);
    txt(x0,237,labels(j),22,paper,'left','bold');
    txt(right,239,tag(j),12,accent(j,:),'right','bold');
    y0 = h.y-h.cell*find(any(m.walkable,2),1,'last');
    tile(x0,y0,right,h.y,[12 24 38]/255);
    for a = x0:h.cell:right
        plot(ax,[a a],[y0 h.y],'Color',grid,'LineWidth',.4);
    end
    for b = y0:h.cell:h.y
        plot(ax,[x0 right],[b b],'Color',grid,'LineWidth',.4);
    end
    for f = find(~m.walkable(1,:))
        u = x0+(f-1)*h.cell;
        tile(u+2,h.y-h.cell+2,u+h.cell-2,h.y-2,grid);
    end
    for k = 1:size(m.islands,1)
        u = x0+(m.islands(k,1)-1)*h.cell;
        v = h.y-(m.islands(k,2)+3)*h.cell;
        tile(u+2,v+2,u+4*h.cell-2,v+4*h.cell-2,[44 65 88]/255);
        for f = 1:3
            plot(ax,[u+8 u+4*h.cell-8],v+[f f]*h.cell,'Color',[54 79 105]/255,'LineWidth',1);
        end
        txt(u+2*h.cell,v+2*h.cell,['K' num2str(k)],14,muted,'center','bold');
    end
    for f = 1:m.armCount
        lane = m.lanes(m.feeds(f,:),1);
        west = x0+(min(lane)-1)*h.cell;
        east = x0+max(lane)*h.cell;
        tile(west+3,y0+3,east-3,y0+6,accent(j,:));
        txt((west+east)/2,y0-11,['A' num2str(f)],10,muted,'center','bold');
    end
    for f = 1:size(m.inbound,1)
        u = x0+(m.inbound(f,1)-.5)*h.cell;
        tile(u-17,h.y-5,u+17,h.y-2,accent(j,:));
    end
    for k = 1:p.robots
        color = accent(j,:);
        if k==1
            color = highlight;
        end
        h.trail(j,k) = plot(ax,NaN,NaN,'Color',color*.54,'LineWidth',1.8);
    end
    for k = p.robots:-1:1
        color = accent(j,:);
        if k==1
            color = highlight;
        end
        h.bot(j,k) = patch(ax,NaN,NaN,color,'LineWidth',.75,'EdgeColor',paper);
        h.nose(j,k) = plot(ax,NaN,NaN,'Color',ink,'LineWidth',1.8);
        h.number(j,k) = txt(0,0,num2str(k),10,ink,'center','bold');
    end
    txt(x0+5,871,'ROBOT 01',12,muted,'left','bold');
    txt(x0+315,871,'PICKUPS',12,muted,'left','bold');
    txt(x0+577,871,'ARM ACTIONS',12,muted,'left','bold');
    h.status(j) = txt(x0+4,913,'STANDBY',18,highlight,'left','bold');
    h.count(j) = txt(x0+314,913,'000',22,paper,'left','bold');
    h.arms(j) = txt(x0+576,913,'000',22,paper,'left','bold');
end
txt(65,1010,'Same routes and transfers. Each panel shows its own positions at the shared time.',16,muted,'left','normal');
txt(1855,1010,'0.05 s   /   LOCAL SIMULATION',13,muted,'right','bold');
    function obj = txt(x,y,str,font,color,align,weight)
        obj = text(ax,x,y,str,'Color',color,'FontName','Segoe UI','FontSize',font,'FontWeight',weight, ...
            'HorizontalAlignment',align,'VerticalAlignment','middle','Interpreter','none');
    end
    function tile(x,y,u,v,color)
        patch(ax,[x u u x],[y y v v],color,'EdgeColor','none');
    end
end
