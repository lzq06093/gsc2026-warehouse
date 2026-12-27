function [movie,report] = film_gate4(file,folder,stillsOnly)
%FILM_GATE4 Read only the sampled replay. No input file or scheduling call.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if nargin<2
    folder = fullfile(root,'out','film_v45');
end
if nargin<3
    stillsOnly = false;
end
if ~isfolder(folder)
    mkdir(folder);
end
data = load(file,'map','name','series','orders','times','scenes','focus','inputSha','eventSha','timeline','facts');
assert(ismember(data.name,["b19" "b20"]) && strlength(data.inputSha)==64 && strlength(data.eventSha)==64);
floorMap = rap.warehouseMap("islands");
assert(isequal(data.map.distance,floorMap.distance) && isequal(data.map.cells,floorMap.cells));
data.map.travel = floorMap.travel;
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
timer = tic;
name = data.name;
movie = string(fullfile(folder,"exception_"+name+".mp4"));
cover = fullfile(folder,name+"_cover.png");
assert(~isfile(cover) && ~isfile(movie),'film:Exists','Use a fresh film folder.');
s = data.scenes;
t = data.times;
assert(isequal(t,[s.timeS]) && all(diff(t)>0));
assert(all(ismember(data.focus,t)));
w = arrayfun(@(x) 3*nnz(x.faults.down)+numel(x.pending)+nnz(x.arms(:,1)~="idle"),s);
[~,peak] = max(w);
h = rap.drawWarehouse(data.map,data.orders,s(1));
done = onCleanup(@() close(h.figure));
v = layout(h,data);
indices = unique([1 peak find(ismember(t,data.focus)) numel(s)]);
report = struct('exampleSeconds',t(indices),'inputSha',data.inputSha);
if ~stillsOnly
    writer = VideoWriter(movie,'MPEG-4');
    writer.FrameRate = 30;
    writer.Quality = 97;
    open(writer);
    finish = onCleanup(@() close(writer));
    indices = 1:numel(s);
end
for i = indices
    h = rap.drawWarehouse(data.map,data.orders,s(i),h);
    update(v,data,s(i));
    frame = print(h.figure,'-RGBImage','-r100');
    assert(isequal(size(frame),[1080 1920 3]));
    if ~stillsOnly
        writeVideo(writer,frame);
    end
    if i==peak
        imwrite(frame,cover);
    end
    if i==1 || i==numel(s) || ismember(t(i),data.focus)
        imwrite(frame,fullfile(folder,name+compose("_%05d.png",t(i))));
    end
    if mod(i,100)==0
        fprintf('%s frame %d/%d seconds=%.2f\n',name,i,numel(s),toc(timer));
    end
end
clear done
if ~stillsOnly
    clear finish
    report = check_film(movie,numel(t),writer.FrameRate,stamp,timer);
end
end

function v = layout(h,d)
navy = [11 32 52]/255;
pale = [175 211 222]/255;
mint = [67 220 185]/255;
amber = [255 190 94]/255;
white = [1 1 1];
panel = d.name=="b19";
width = round(h.figure.PaperSize(1)*100);
scale = min((1872-362*panel)/width,840/1080);
banner = findall(h.figure,'Type','text','String','HEAVY ZONE   /   M-710iC/50');
assert(isscalar(banner));
banner.String = "WAREHOUSE   /   EVENT REPLAY";
for tx = findall(h.figure,'Type','text').'
    tx.FontSize = max(6.5,tx.FontSize*scale);
end
for ax = findall(h.figure,'Type','axes').'
    p = ax.Position.*[width 1080 width 1080];
    ax.Position = (p*scale+[24 118 0 0])./[1920 1080 1920 1080];
end
h.figure.Position = [10 10 1920 1080];
h.figure.PaperSize = [19.2 10.8];
h.figure.PaperPosition = [0 0 19.2 10.8];
h.figure.Color = [244 248 250]/255;
h.figure.InvertHardcopy = 'off';
a = axes('Parent',h.figure,'Units','normalized','Position',[0 0 1 1], ...
    'XLim',[0 1920],'YLim',[0 1080],'Visible','off','NextPlot','add','Color','none');
patch(a,[0 1920 1920 0],[0 0 106 106],navy,'EdgeColor','none');
patch(a,[0 1920 1920 0],[968 968 1080 1080],navy,'EdgeColor','none');
title = "Combined exception handling";
if panel
    patch(a,[1540 1920 1920 1540],[106 106 968 968],navy,'EdgeColor','none');
    title = "Equipment faults, label failures and recalls";
end
label(a,28,1026,"B"+extractAfter(d.name,1),28,mint);
line(a,[118 118],[1003 1050],'Color',[0.28 0.50 0.58],'LineWidth',1.3);
label(a,145,1027,title,24,white);
tag = "LOCAL CHECK";
if d.series=="rehearsal"
    tag = "REHEARSAL";
elseif d.series=="repeat"
    tag = "REUSED ORDERS";
end
label(a,1410,1028,"GATE 04    /    "+tag,15,pale);
v.timer = label(a,1745,1028,"",18,white);
v.last = d.times(end);
v.state = label(a,28,76,"",15,white);
v.requests = label(a,1110,76,"",14,pale);
v.custody = label(a,1480,76,"",14,mint);
line(a,[28 1891],[34 34],'Color',[0.22 0.36 0.43],'LineWidth',3);
v.progress = line(a,[28 28],[34 34],'Color',mint,'LineWidth',3);
for t = d.timeline
    x = 28+1863*t/v.last;
    line(a,[x x],[24 44],'Color',amber,'LineWidth',1.2);
end
v.pointer = line(a,28,34,'Marker','o','MarkerSize',8,'MarkerFaceColor',mint,'Color',navy);
if panel
    label(a,1576,919,"INCIDENT LOG",17,mint);
    line(a,[1576 1872],[885 885],'Color',[0.30 0.45 0.52]);
    for i = 1:7
        v.at(i) = label(a,1576,840-(i-1)*100,"",12,pale);
        v.what(i) = label(a,1576,810-(i-1)*100,"",15,white);
    end
    label(a,1576,137,"Times in model seconds",12,pale);
end
end

function update(v,d,s)
t = s.timeS;
v.timer.String = compose("%05d s",t);
v.requests.String = "Open requests    "+string(numel(s.pending));
v.custody.String = "Sent    "+string(s.counts(end))+"    /    Staff calls    "+string(s.faults.calls);
x = 28+1863*t/v.last;
v.progress.XData = [28 x];
v.pointer.XData = x;
hits = find(d.timeline<=t);
v.state.String = "Receiving and storing boxes";
if ~isempty(hits)
    j = hits(end);
    v.state.String = "Latest event     "+string(d.timeline(j))+" s     /     "+d.facts(j);
end
if t==v.last
    v.state.String = "Replay complete";
end
if isfield(v,'at')
    for i = 1:numel(v.at)
        if i<=numel(hits)
            j = hits(end-i+1);
            v.at(i).String = string(d.timeline(j))+" s";
            v.what(i).String = d.facts(j);
        else
            v.at(i).String = "";
            v.what(i).String = "";
        end
    end
end
end

function h = label(a,x,y,txt,sizePt,ink)
h = text(a,x,y,txt,'FontName','Arial','FontSize',sizePt,'FontWeight','bold', ...
    'Color',ink,'Interpreter','none','HorizontalAlignment','left','VerticalAlignment','middle');
end
