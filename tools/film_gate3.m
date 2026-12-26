function [movie,report] = film_gate3(file,folder,stillsOnly)
%FILM_GATE3 Project checkpoint f18 without access to the original data.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'));
if nargin<2
    folder = fullfile(root,'out','film_v35');
end
if nargin<3
    stillsOnly = false;
end
if ~isfolder(folder)
    mkdir(folder);
end
movie = string(fullfile(folder,'flow_18.mp4'));
cover = fullfile(folder,'cover.png');
assert(~isfile(movie) && ~isfile(cover),'film:Exists','Use a fresh output directory.');
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
timer = tic;
caption = "CASE 18   /   SYNTHETIC";
if isstruct(file)
    d = file;
else
    archive = load(file,'record');
    p = archive.record;
    assert(p.stage=="S9" && p.name=="f18" && p.status=="passed" && ~p.details.stalled);
    d = p.details.data;
    base = fileparts(fileparts(fileparts(fileparts(file))));
    if ~isfile(fullfile(base,'synthetic.txt'))
        caption = "GATE 3   /   CASE 18   /   LOCAL";
    end
end
assert(d.plan.index==18 && d.plan.stock && size(d.stops,1)==3 && numel(d.requests)==3);
[W,orders] = restoreScene(d);
special = [W.requests.timeS W.requests.endedS d.stops(:,2).'+d.stops(:,3).'/2];
base = round(linspace(0,W.timeS,min(W.timeS+1,1200)));
focus = reshape(special+(-5:5).',1,[]);
times = unique([base focus(focus>=0 & focus<=W.timeS)]);
S = rap.warehouseScene(W,times);
assert(all(sum(vertcat(S.counts),2)==numel(W.ids)));
assert(S(end).counts(end)==nnz(d.states=="Shipped"));
weight = arrayfun(@(a) nnz(a.arms(:,1)~="idle")+nnz(a.racks(:,1)~="idle")+ ...
    nnz(a.doors(:,1)~="idle")+numel(a.pending)+nnz([a.robots{:,4}]),S);
[~,pick] = max(weight);
indices = unique([1 pick numel(times) arrayfun(@(x) find(times==x,1),special)]);
report = struct('coverS',times(pick),'samples',times(indices));
fprintf('Cover %d s, samples %s\n',times(pick),mat2str(times(indices)));
map = W.map;
h = rap.drawWarehouse(map,orders,S(1));
cleanup = onCleanup(@() close(h.figure));
banner = findall(h.figure,'Type','text','String','OVERHEAD   /   SYNTHETIC RUN');
assert(isscalar(banner));
banner.String = caption;
if ~stillsOnly
    writer = VideoWriter(movie,'MPEG-4');
    writer.FrameRate = 30;
    writer.Quality = 97;
    open(writer);
    finish = onCleanup(@() close(writer));
    indices = 1:numel(times);
end
for i = indices
    h = rap.drawWarehouse(map,orders,S(i),h);
    for j = 1:map.armCount
        pair = S(i).arms(j,2:3);
        if all(pair~="")
            h.item(j).String = pair(1)+"  /  "+extractAfter(pair(2),"-");
        end
    end
    if ~isempty(S(i).pending)
        h.pendingIds.FontSize = 12-2*(numel(S(i).pending)==3);
        h.pendingIds.String = join(S(i).pending,"   ");
    else
        h.pendingIds.FontSize = 12;
    end
    frame = print(h.figure,'-RGBImage','-r100');
    assert(isequal(size(frame),[1080 1920 3]));
    if ~stillsOnly
        writeVideo(writer,frame);
    end
    if i==pick
        imwrite(frame,cover);
    end
    if any(times(i)==special) || i==1 || i==numel(times)
        imwrite(frame,fullfile(folder,compose("at_%05d.png",times(i))));
    end
    if mod(i,100)==0
        fprintf('Flow %d / %d elapsed %.2f s\n',i,numel(times),toc(timer));
    end
end
clear cleanup
if ~stillsOnly
    clear finish
    report = check_film(movie,numel(times),writer.FrameRate,stamp,timer);
end
end

function [W,orders] = restoreScene(d)
W.twoArms = true;
W.map = rap.warehouseMap("islands");
W.timeS = d.report.endS;
orders = "order "+string(1:numel(d.plan.ranks));
tags = compose("O%02d",1:numel(orders));
W.ids = replace(d.ids,tags,orders);
W.requests = d.requests;
for k = 1:numel(W.requests)
    W.requests(k).boxId = replace(d.requests(k).boxId,tags,orders);
end
W.armCalls = struct('timeS',{});
for k = 1:numel(d.calls)
    W.armCalls(k).timeS = d.calls{k}.timeS;
end
rows = split(replace(d.events(:),tags,orders),"|");
W.log = repmat(struct('timeS',0,'type',"",'kind',"",'robotId',"",'boxId',"", ...
    'palletId',"",'place',"",'outcome',""),1,size(rows,1));
for k = 1:size(rows,1)
    W.log(k).timeS = str2double(rows(k,2));
    if any(rows(k,3)==["OrderArrival" "BoxArrival" "RobotFailure" "RobotRecovery" "RecallRequest"])
        W.log(k).type = rows(k,3);
    else
        W.log(k).type = "TaskCompletion";
        W.log(k).kind = rows(k,3);
    end
    W.log(k).robotId = rows(k,4);
    W.log(k).boxId = rows(k,5);
    W.log(k).palletId = rows(k,6);
    W.log(k).place = rows(k,8);
    W.log(k).outcome = rows(k,9);
end
W.deckLog = repmat(struct('timeS',0,'palletId',"",'why',"",'boxes',[]),1,numel(d.decks));
for k = 1:numel(d.decks)
    line = split(replace(d.decks(k),tags,orders),"|");
    W.deckLog(k).timeS = str2double(line(1));
    W.deckLog(k).palletId = line(2);
    W.deckLog(k).why = line(3);
    names = extractBefore(line(5:end),",");
    W.deckLog(k).boxes = struct('boxId',num2cell(names.'));
end
W.paths = cell(size(d.tracks));
delta = [0 -1;-1 0;0 0;1 0;0 1];
for j = 1:numel(d.tracks)
    tokens = regexp(char(d.tracks(j)),'(\d+)([SW.EN])','tokens');
    counts = cellfun(@(x) str2double(x{1}),tokens);
    codes = cellfun(@(x) find('SW.EN'==x{2}),tokens);
    assert(sum(counts)==W.timeS);
    steps = delta(repelem(codes,counts),:);
    W.paths{j} = cumsum([W.map.robots(j,:);steps],1);
end
end
