function h = drawIslands(map,orderIds,s,h)
%DRAWISLANDS Update the same vector artists for every observed second.
%   Inputs - Island map, order identifiers, snapshot and optional existing handles.
%   Outputs - Updated floor and inventory panel handles.
%   Units - cells, pixels and model seconds.
%   Errors - MATLAB validation or assertion failures can occur.
if nargin<4 || isempty(h)
    if isfield(s,'heavy') && ~isfield(map,'armModels')
        map = rap.heavyMap(map);
    end
    h = create(map,reshape(string(orderIds),1,[]),size(s.robots,1));
end
L = h.layout;
ids = s.boxes(:,1);
where = s.boxes(:,2);
[found,j] = ismember(where,h.slotNames);
stock = strings(numel(h.slotNames),1);
stock(j(found)) = ids(found);
queues = strings(size(L.beltSlots,1),1);
for b = 1:numel(s.belts)
    fifo = s.belts{b};
    assert(fifo(1)==map.queueNames(b) && numel(fifo)<=map.beltCount+1);
    queues((b-1)*map.beltCount+(1:numel(fifo)-1)) = fifo(2:end);
end
staged = strings(numel(h.feeds),1);
[found,j] = ismember(where,h.feeds);
staged(j(found)) = ids(found);
paint(h.stock,h.stockAlert,h,stock,h.slotXY,h.slotSize,s.pending);
paint(h.belt,h.beltAlert,h,queues,h.beltXY,h.beltSize,s.pending);
paint(h.feed,h.feedAlert,h,staged,h.feedXY,h.feedSize,s.pending);
marked = ismember(ids,s.pending);
places = where(marked);
for j = 1:numel(h.ports)
    tile(h.port(j),h.portQty(j),nnz(where==h.ports(j)),h.tile,any(places==h.ports(j)),h);
end
robotXY = screen(h,cell2mat(s.robots(:,1:2)));
for j = 1:size(robotXY,1)
    pos = robotXY(j,:);
    loadId = s.robots{j,3};
    stop = s.robots{j,4};
    face = h.base;
    state = "free";
    if loadId~=""
        state = "loaded";
    end
    if stop
        face = h.alert;
        state = "stopped";
    end
    set(h.robot(j),'XData',pos(1)+h.circle(:,1),'YData',pos(2)+h.circle(:,2), ...
        'FaceColor',face,'UserData',s.robots(j,:));
    if any(all(map.lanes==cell2mat(s.robots(j,1:2)),2)) || any(all(map.inbound==cell2mat(s.robots(j,1:2)),2))
        pos = pos+[0 3];
        set(h.robot(j),'YData',pos(2)+h.circle(:,2));
    end
    h.robotId(j).Position = pos;
    h.fleet(j).String = state;
    h.fleet(j).Color = face;
    cargo = h.cargo(j);
    if loadId==""
        cargo.Visible = 'off';
    else
        paintBox(cargo,pos+[0 17],[21 10],shade(h,loadId),any(loadId==s.pending),h);
    end
end
deck = string(s.pallets(:,2));
showArms(h,map,s,deck,where,ids,places);
for j = 1:numel(h.dockNames)
    targets = find(deck==h.dockNames(j));
    for k = 1:L.capacity
        q = 0;
        face = h.tile;
        pending = false;
        if k<=numel(targets)
            p = targets(k);
            q = s.pallets{p,3};
            face = shade(h,s.pallets{p,1});
            pending = any(places==s.pallets{p,1});
        end
        tile(h.dock(j,k),h.dockQty(j,k),q,face,pending,h);
    end
    h.more(j).String = "";
    if numel(targets)>L.capacity
        h.more(j).String = "+"+string(numel(targets)-L.capacity);
    end
end
h.clock.String = sprintf('%02d:%02d:%02d',floor(s.timeS/3600),mod(floor(s.timeS/60),60),mod(s.timeS,60));
h.sec.String = string(s.timeS)+" s";
h.truck.String = "TRUCK   AWAY";
if s.truck
    h.truck.String = "TRUCK   OPEN";
end
for j = 1:numel(s.counts)
    h.count(j).String = string(s.counts(j));
end
h.busy.String = string(nnz(s.racks(:,1)~="idle"))+" / "+string(size(s.racks,1));
h.pending.String = string(numel(s.pending));
if isempty(s.pending)
    h.pendingBorder.Visible = 'off';
else
    h.pendingBorder.Visible = 'on';
end
h.pendingIds.String = shorten(join(s.pending,"   "),31);
if isempty(s.pending)
    h.pendingIds.String = "No open requests";
end
h.moving.String = "In transfer  "+string(nnz(deck=="MOVE"));
if isfield(s,'heavy')
    emphasize(h,s,stock,queues,staged);
end
if isfield(s,'cart')
    h = rap.drawCart(h,s);
end
if isfield(s,'priority')
    h = rap.drawPriority(h,s,stock,queues,staged);
end
if isfield(s,'faults')
    h = rap.drawFaults(h,s,robotXY);
end
if isfield(s,'battery')
    h = rap.drawBattery(h,map,s.battery,robotXY);
end
end

function showArms(h,map,s,deck,where,ids,places)
L = h.layout;
modes = [s.doors(:,1);s.racks(:,1);s.arms(:,1)];
tips = h.armXY;
for j = 1:size(s.doors,1)
    tips(j,:) = screen(h,L.belts(j,:));
    if s.doors(j,1)=="collect"
        tips(j,:) = screen(h,s.cart.anchor+[0.5 0.5]);
    end
end
for j = 1:size(s.racks,1)
    actor = size(s.doors,1)+j;
    target = s.racks(j,3);
    if s.racks(j,1)=="pass"
        tips(actor,:) = screen(h,L.belts(map.queueNames==target,:));
    elseif target~=""
        tips(actor,:) = h.slotXY(h.slotNames==target,:);
    end
end
for j = 1:map.armCount
    actor = size(tips,1)-map.armCount+j;
    i = find(deck=="A"+string(j),1);
    q = 0;
    face = h.tile;
    recall = false;
    if ~isempty(i)
        q = s.pallets{i,3};
        face = shade(h,s.pallets{i,1});
        recall = any(places==s.pallets{i,1});
    end
    tile(h.order(j),h.qty(j),q,face,recall,h);
    tile(h.problem(j),h.problemQty(j),s.problem{j,2},h.problemInk,any(places==s.problem{j,1}),h);
    h.qty(j).String = string(q);
    h.problemQty(j).String = string(s.problem{j,2});
    source = where(ids==s.arms(j,2));
    tips(actor,:) = screen(h,L.order(j,:));
    if s.arms(j,1)=="scan" && any(ismember(h.feeds,source))
        tips(actor,:) = h.feedXY(h.feeds==source,:);
    elseif any(s.arms(j,1)==["take" "sort"])
        tips(actor,:) = screen(h,L.problem(j,:));
    elseif s.arms(j,1)=="fetch"
        tips(actor,:) = screen(h,L.out);
    end
    h.action(j).String = upper(s.arms(j,1));
    h.item(j).String = shorten(join(s.arms(j,2:3),"   "),22);
end
for j = 1:numel(modes)
    start = h.armXY(j,:);
    tip = tips(j,:);
    color = h.idle;
    if modes(j)=="idle"
        tip = start;
    else
        color = h.active;
        distance = norm(tip-start);
        cap = 59;
        if modes(j)=="fetch"
            cap = 35;
        end
        if modes(j)=="scan"
            cap = 37;
        end
        tip = start+(tip-start)*min(0.82,cap/max(1,distance));
    end
    set(h.reach(j),'XData',[start(1) tip(1)],'YData',[start(2) tip(2)],'Color',color);
    set(h.arm(j),'FaceColor',color,'UserData',modes(j));
end
end

function emphasize(h,s,stock,queues,staged)
ids = s.heavy;
drawBorder(h.heavyStock,h.slotXY,h.slotSize,stock,ids);
drawBorder(h.heavyBelt,h.beltXY,h.beltSize,queues,ids);
drawBorder(h.heavyFeed,h.feedXY,h.feedSize,staged,ids);
locations = s.boxes(ismember(s.boxes(:,1),ids),2);
for j = 1:numel(h.ports)
    bold(h.port(j),any(locations==h.ports(j)),h);
end
for j = 1:numel(h.cargo)
    if any(s.robots{j,3}==ids)
        bold(h.cargo(j),true,h);
    end
end
for j = 1:numel(h.order)
    both = string(s.pallets(:,2))=="A"+string(j);
    bold(h.order(j),any(ismember(string(s.pallets(both,1)),locations)),h);
    bold(h.problem(j),any(locations==s.problem{j,1}),h);
end
for j = 1:numel(h.dockNames)
    list = find(string(s.pallets(:,2))==h.dockNames(j));
    for k = 1:min(numel(list),h.layout.capacity)
        bold(h.dock(j,k),any(locations==s.pallets{list(k),1}),h);
    end
end
end

function bold(obj,active,h)
if active
    if ~isequal(obj.EdgeColor,h.alert)
        obj.EdgeColor = h.base;
    end
    obj.LineWidth = 3.1;
end
end

function drawBorder(obj,xy,sizes,data,ids)
mask = ismember(data,ids);
at = xy(mask,:);
wh = sizes(mask,:)+1;
x = at(:,1)+wh(:,1).*[-0.5 0.5 0.5 -0.5 -0.5 NaN];
y = at(:,2)+wh(:,2).*[-0.5 -0.5 0.5 0.5 -0.5 NaN];
set(obj,'XData',reshape(x.',1,[]),'YData',reshape(y.',1,[]),'UserData',data(mask));
end

function h = create(m,orders,n)
L = rap.sceneLayout(m);
h.layout = L;
h.orders = orders;
h.slotNames = [m.slots.slotId];
h.feeds = reshape(m.feedNames.',1,[]);
h.ports = ["IN-"+string(1:size(m.inbound,1)) "RET" "HOLD"];
h.palette = [0 114 178;230 159 0;0 148 110;190 100 156;86 180 233;213 94 0;240 216 67;66 69 84]/255;
h.alert = [209 35 48]/255;
h.problemInk = [164 68 99]/255;
h.base = [22 48 71]/255;
h.active = [0 117 119]/255;
h.idle = [99 122 141]/255;
h.tile = [222 232 238]/255;
h.empty = [239 244 247]/255;
ink = h.base;
note = [67 91 111]/255;
white = [1 1 1];
h.scale = min(1220/L.size(1),940/(L.truck(2)-0.5));
h.origin = [646 55]-[(L.size(1)+1)*h.scale/2 0.5*h.scale];
s = h.scale;
h.figure = figure('Visible','off','Color',[244 248 250]/255,'Units','pixels', ...
    'Position',[10 10 1920 1080],'MenuBar','none','ToolBar','none','NumberTitle','off', ...
    'InvertHardcopy','off','PaperUnits','inches','PaperSize',[19.2 10.8], ...
    'PaperPosition',[0 0 19.2 10.8],'Resize','off');
ax = axes('Parent',h.figure,'Units','normalized','Position',[0 0 1 1],'Visible','off', ...
    'XLim',[0 1920],'YLim',[0 1080],'NextPlot','add','SortMethod','childorder');
h.axes = ax;
rect(ax,[960 1038],[1920 84],ink);
label(ax,[40 1038],"ISLAND OPERATIONS",21,white,"left");
if isfield(m,'armModels')
    label(ax,[424 1037],"HEAVY ZONE   /   M-710iC/50",13,[0.57 0.81 0.86],"left");
else
    label(ax,[424 1037],"OVERHEAD   /   SYNTHETIC RUN",13,[0.57 0.81 0.86],"left");
end
rect(ax,[797 1038],[16 16],h.active);
label(ax,[813 1037],"Rack in",11,white,"left");
rect(ax,[914 1038],[16 16],[0.47 0.60 0.70]);
label(ax,[930 1037],"Rack out",11,white,"left");
h.moving = label(ax,[1252 1037],"",13,white,"right");
label(ax,[1320 1038],"MODEL TIME",12,[0.57 0.81 0.86],"left");
h.clock = label(ax,[1624 1038],"",23,white,"center");
h.sec = label(ax,[1870 1038],"",14,white,"right");
rect(ax,[1596 498],[612 996],white);
cloud(ax,screen(h,L.floor),repmat([s-1.8 s-1.8],size(L.floor,1),1),h.tile);
% Derive one-way arrows from forbidden directed edges.
% Each cell has at most two forbidden vertical directions.
arrows = NaN(8*size(L.floor,1),2);
used = 0;
for p = L.floor.'
    for direction = [-1 1]
        to = p.'+[0 direction];
        if to(2)>=1 && to(2)<=L.size(2) && m.walkable(to(2),to(1)) && m.travel(p.',to)>1
            mid = screen(h,(p.'+to)/2);
            arrows(used+(1:3),:) = mid+[-6 3*direction;0 -3*direction;6 3*direction];
            used = used+4;
        end
    end
end
arrows = arrows(1:used,:);
line(ax,arrows(:,1),arrows(:,2),'Color',note,'LineWidth',1.3);
for i = 1:size(L.centers,1)
    center = screen(h,L.centers(i,:));
    rect(ax,center,s*[3.97 3.97],[0.76 0.82 0.86]);
    rect(ax,center+[0.29*m.facing(i)*s 0],s*[3.05 2.38],white);
    f = m.facing(i);
    tip = center+[1.77*s*f 0];
    patch(ax,tip(1)+f*[-7 6 -7],tip(2)+[9 0 -9],h.active,'EdgeColor','none');

end
h.slotXY = screen(h,L.slots);
depth = 0.53*s/L.levels-0.85;
h.slotSize = [repmat(depth,numel(h.slotNames),1) repmat(0.47*s,numel(h.slotNames),1)];
h.slotSize(L.rear,:) = fliplr(h.slotSize(L.rear,:));
h.beltXY = screen(h,L.beltSlots);
h.beltSize = repmat([0.51 0.34]*s,size(h.beltXY,1),1);
doorRows = numel(m.belts)*m.beltCount;
h.beltSize(1:doorRows,:) = repmat([0.34 0.21]*s,doorRows,1);
for j = numel(m.belts)+1:size(L.belts,1)
    color = [0.47 0.60 0.70];
    if any(m.queueNames(j)==m.rackIn)
        color = h.active;
    end
    pos = screen(h,L.belts(j,:));
    rect(ax,pos,[0.62 0.87]*s,color);
end
cloud(ax,screen(h,L.robots),repmat([0.88 0.88]*s,size(L.robots,1),1),[0.73 0.87 0.86]);
cloud(ax,screen(h,L.lanes),repmat([0.89 0.86]*s,size(L.lanes,1),1),[0.93 0.78 0.53]);
h.feedXY = screen(h,L.lanes)-[0 0.30*s];
h.feedSize = repmat([0.72 0.23]*s,size(h.feedXY,1),1);
h.stock = cloud(ax,h.slotXY,h.slotSize,h.empty);
h.belt = cloud(ax,h.beltXY,h.beltSize,h.empty);
h.feed = cloud(ax,h.feedXY,h.feedSize,h.empty);
ports = [m.positions(1:2,1:2)/m.cellMm+0.5;L.returns;L.hold];
for k = 1:size(ports,1)
    xy = screen(h,ports(k,:));
    delta = [0 40];
    if k<=numel(m.belts)
        delta = [0 -46];
    else
        xy = xy+[0 81];
    end
    if k>numel(m.belts)
        delta = [0 -32];
    end
    label(ax,xy+delta,h.ports(k),11,ink,"center");
    h.port(k) = rect(ax,xy,[40 23],h.tile);
    h.portQty(k) = label(ax,xy,"",11,ink,"center");
end
label(ax,screen(h,mean(L.robots,1))-[0 46],"ROBOT HOMES",11,note,"center");
for k = 1:numel(m.belts)
    label(ax,screen(h,L.belts(k,:))-[0 46],m.belts(k),11,note,"center");
end
h = stations(h,m,n,note);
end

function h = stations(h,m,n,note)
L = h.layout;
s = h.scale;
ink = h.base;
ax = h.axes;
orders = h.orders;
white = [1 1 1];
for j = 1:m.armCount
    for i = 1:2
        pos = screen(h,L.order(j,:));
        title = "ORDER";
        if i==2
            pos = screen(h,L.problem(j,:));
            title = "ISSUE";
        end
        label(ax,pos-[0 30],title,11,note,"center");
        tileHandle = rect(ax,pos,[53 31],h.tile);
        number = label(ax,pos,"",12,ink,"center");
        if i==1
            h.order(j) = tileHandle;
            h.qty(j) = number;
        else
            h.problem(j) = tileHandle;
            h.problemQty(j) = number;
        end
    end
end
base = [L.doors;L.centers;L.arms];
h.armXY = screen(h,base);
theta = (0:10:360).';
unit = [cosd(theta) sind(theta)];
names = ["U"+string(1:size(L.doors,1)) "K"+string(1:size(L.centers,1)) "A"+string(1:m.armCount)];
for k = 1:size(base,1)
    h.reach(k) = line(ax,NaN,NaN,'LineWidth',4,'Marker','o','MarkerSize',5);
    pos = h.armXY(k,:);
    h.arm(k) = patch(ax,pos(1)+18*unit(:,1),pos(2)+18*unit(:,2),h.idle,'EdgeColor','none');
    if isfield(m,'armModels')
        models = [m.armModels.door m.armModels.rack m.armModels.outbound];
        if models(k)=="M-710iC/50"
            shape = [19 12;12 19;-12 19;-19 12;-19 -12;-12 -19;12 -19;19 -12];
            set(h.arm(k),'XData',pos(1)+shape(:,1),'YData',pos(2)+shape(:,2), ...
                'EdgeColor',ink,'LineWidth',2.2);
            set(h.reach(k),'LineWidth',6,'Marker','s','MarkerSize',7);
        end
    end
    label(ax,pos,names(k),11,white,"center");
end
point = screen(h,[m.exit(1) L.arms(1,2)+0.82]);
label(ax,point,"EXIT",11,ink,"center");
h.dockNames = ["OUT" "TRUCK"];
label(ax,[44 55+s*(L.out(2)-0.5)],"OUTBOUND",12,ink,"left");
h.truck = label(ax,[635 55+s*(L.truck(2)-0.5)],"",12,ink,"left");
for j = 1:2
    docks = [L.out;L.truck];
    center = screen(h,docks(j,:));
    for k = 1:L.capacity
        pos = center+[41*(k-0.5-L.capacity/2) 0];
        h.dock(j,k) = rect(ax,pos,[37 28],h.tile);
        h.dockQty(j,k) = label(ax,pos,"",11,ink,"center");
    end
    h.more(j) = label(ax,center+[41*L.capacity/2+13 0],"",11,ink,"left");
end
if isfield(m,'armModels')
    h.heavyStock = outline(ax,ink);
    h.heavyBelt = outline(ax,ink);
    h.heavyFeed = outline(ax,ink);
    set([h.heavyStock h.heavyBelt h.heavyFeed],'LineWidth',2.5);
    label(ax,[1868 37],"Bold edge  /  heavy",11,ink,"right");
end
h.stockAlert = outline(ax,h.alert);
h.beltAlert = outline(ax,h.alert);
h.feedAlert = outline(ax,h.alert);
h.circle = unit*15;
for k = 1:n
    h.robot(k) = patch(ax,unit(:,1),unit(:,2),ink,'EdgeColor','w','LineWidth',1.2);
    h.cargo(k) = rect(ax,[0 0],[21 10],white);
    h.robotId(k) = label(ax,[0 0],string(k),12,white,"center");
end
% Fixed-width control panel. The largest label leaves room for four digits.
label(ax,[1320 953],"INVENTORY",16,ink,"left");
label(ax,[1870 953],"BOXES",11,note,"right");
labels = ["Expected" "Inbound" "Intake belts" "On robots" "Rack inputs" "In slots" ...
    "Rack outputs" "At feeds" "Order pallets" "Issue pallets" "Returned" "On hold" "Shipped"];
for k = 1:numel(labels)
    x = 1320+290*floor((k-1)/7);
    y = 903-39*mod(k-1,7);
    label(ax,[x y],labels(k),13,note,"left");
    h.count(k) = label(ax,[x+247 y],"",15,ink,"right");
end
rect(ax,[1590 607],[543 70],[1 0.94 0.93]);
label(ax,[1336 618],"RECALL",12,h.alert,"left");
h.pending = label(ax,[1351 590],"",14,h.alert,"center");
h.pendingBorder = rect(ax,[1650 606],[405 42],white);
set(h.pendingBorder,'FaceColor','none','EdgeColor',h.alert,'LineWidth',1.6);
h.pendingIds = label(ax,[1460 605],"",12,ink,"left");
label(ax,[1320 536],"OUTBOUND ARMS",14,ink,"left");
for k = 1:m.armCount
    y = 488-41*(k-1);
    label(ax,[1320 y],"A"+string(k),13,ink,"left");
    h.action(k) = label(ax,[1374 y],"",12,h.active,"left");
    h.item(k) = label(ax,[1487 y],"",12,note,"left");
end
label(ax,[1320 351],"RACK ARMS BUSY",14,ink,"left");
h.busy = label(ax,[1860 351],"",15,h.active,"right");
label(ax,[1320 293],"FLEET",14,ink,"left");
for k = 1:n
    x = 1353+(k-1)*500/max(1,n-1);
    label(ax,[x 248],"R"+string(k),12,ink,"center");
    h.fleet(k) = label(ax,[x 218],"",11,note,"center");
end
label(ax,[1320 160],"ORDERS",14,ink,"left");
for k = 1:min(8,numel(orders))
    x = 1320+140*mod(k-1,4);
    y = 115-42*floor((k-1)/4);
    rect(ax,[x+11 y],[22 20],h.palette(k,:));
    label(ax,[x+31 y],shorten(orders(k),7),12,ink,"left");
end
label(ax,[1320 38],"Red outline   /   open recall",12,h.alert,"left");
end

function value = shorten(value,n)
if strlength(value)>n
    value = extractBefore(value,n-1)+"..";
end
end

function xy = screen(h,p)
xy = h.origin+p*h.scale;
end

function color = shade(h,id)
i = find(arrayfun(@(x) startsWith(id,x+"-"),h.orders),1);
if isempty(i)
    color = h.problemInk;
else
    color = h.palette(1+mod(i-1,size(h.palette,1)),:);
end
end

function paint(obj,outline,h,data,xy,sz,pending)
rgb = repmat(h.empty,numel(data),1);
for i = 1:numel(h.orders)
    mask = startsWith(data,h.orders(i)+"-");
    rgb(mask,:) = repmat(h.palette(1+mod(i-1,size(h.palette,1)),:),nnz(mask),1);
end
set(obj,'FaceVertexCData',rgb,'UserData',data);
mask = ismember(data,pending);
at = xy(mask,:);
wh = sz(mask,:)+2;
x = at(:,1)+wh(:,1).*[-0.5 0.5 0.5 -0.5 -0.5 NaN];
y = at(:,2)+wh(:,2).*[-0.5 -0.5 0.5 0.5 -0.5 NaN];
set(outline,'XData',reshape(x.',1,[]),'YData',reshape(y.',1,[]),'UserData',data(mask));
end

function obj = outline(ax,color)
obj = line(ax,NaN,NaN,'Color',color,'LineWidth',2.1);
end

function tile(box,txt,n,color,alert,h)
box.FaceColor = color;
txt.String = string(n);
if n==0
    box.FaceColor = h.tile;
    txt.String = "";
end
txt.Color = h.base;
if n>0 && dot(color,[0.3 0.6 0.1])<0.54
    txt.Color = [1 1 1];
end
if alert
    set(box,'EdgeColor',h.alert,'LineWidth',2.2);
else
    set(box,'EdgeColor','none');
end
end

function paintBox(box,pos,size,color,alert,h)
xy = pos+[-1 -1;1 -1;1 1;-1 1].*size/2;
set(box,'XData',xy(:,1),'YData',xy(:,2),'FaceColor',color,'Visible','on');
if alert
    set(box,'EdgeColor',h.alert,'LineWidth',2);
else
    set(box,'EdgeColor',[1 1 1],'LineWidth',0.7);
end
end

function obj = cloud(ax,xy,wh,color)
n = size(xy,1);
v = repelem(xy,4,1)+repmat([-1 -1;1 -1;1 1;-1 1],n,1).*repelem(wh/2,4,1);
obj = patch(ax,'Faces',reshape(1:4*n,4,n).','Vertices',v,'EdgeColor','none', ...
    'FaceVertexCData',repmat(color,n,1),'FaceColor','flat');
end

function obj = rect(ax,pos,wh,color)
v = pos+[-1 -1;1 -1;1 1;-1 1].*wh/2;
obj = patch(ax,v(:,1),v(:,2),color,'EdgeColor','none');
end

function obj = label(ax,pos,txt,sz,color,align)
obj = text(ax,pos(1),pos(2),txt,'FontName','Arial','FontSize',sz,'FontWeight','bold', ...
    'Interpreter','none','Color',color,'VerticalAlignment','middle','HorizontalAlignment',align);
end
