function h = drawWarehouse(map,orderIds,scene,h)
%DRAWWAREHOUSE Build an invisible overview once and update its artists in place.
%   Inputs - Layout, order identifiers, scene and optional prior handles.
%   Outputs - Figure and reusable graphics objects for either layout.
%   Units - cells, pixels and model seconds.
%   Errors - No named project error is declared here.
if map.layout=="islands"
    if nargin<4
        h = [];
    end
    h = rap.drawIslands(map,orderIds,scene,h);
    if isfield(scene,'oversize')
        h = rap.drawOversize(h,scene.oversize);
    end
    return
end
if nargin<4 || isempty(h)
    h = create(map,reshape(string(orderIds),1,[]),size(scene.robots,1));
end
L = h.layout;
scale = h.scale;
ink = h.ink;
p = scene.pallets;
where = string(p(:,2));
ids = scene.boxes(:,1);
places = scene.boxes(:,2);
pending = ismember(ids,scene.pending);
colors = colorIndex(ids,h);
% Paint the occupancy of every shelf level independently of the other levels.
inRack = startsWith(places,"S");
[found,index] = ismember(places(inRack),h.slots);
assigned = colors(inRack);
rack = repmat(h.empty,numel(h.slots),1);
rack(index(found),:) = h.palette(assigned(found),:);
h.stock.FaceVertexCData = rack;
[~,marked] = ismember(places(inRack & pending),h.slots);
border(h.rackAlert,screen(h,L.slots(marked(marked>0),:)),[0.84/L.levels 0.85]*scale);
robots = cell2mat(scene.robots(:,1:2));
for k = 1:size(L.lanes,1)
    i = find(places==h.feeds(k),1);
    show(h.staged(k),~isempty(i));
    show(h.feedAlert(k),~isempty(i) && pending(i));
    if ~isempty(i)
        h.staged(k).FaceColor = h.palette(colors(i),:);
        center = screen(h,L.lanes(k,:));
        if any(all(robots==L.lanes(k,:),2))
            move(h.staged(k),center-[0 0.39*scale],[0.65 0.13]*scale);
        else
            move(h.staged(k),center,[0.55 0.55]*scale);
        end
    end
end
for k = 1:numel(h.ports)
    h.portCount(k).String = string(nnz(places==h.ports(k)));
end
for r = 1:size(robots,1)
    pos = screen(h,robots(r,:));
    carried = scene.robots{r,3};
    stop = scene.robots{r,4};
    color = ink;
    state = "Free";
    h.robotId(r).Position = pos-[0 0.08*scale*(carried~="")];
    show(h.cargo(r),carried~="");
    if carried~=""
        state = "Loaded";
        h.cargo(r).FaceColor = h.palette(colorIndex(carried,h),:);
        move(h.cargo(r),pos+[0 0.265*scale],[0.39 0.255]*scale);
        if any(scene.pending==carried)
            set(h.cargo(r),'EdgeColor',h.alert,'LineWidth',2.4);
        else
            set(h.cargo(r),'EdgeColor','w','LineWidth',1);
        end
    end
    if stop
        color = h.alert;
        state = "Stopped";
    end
    set(h.robot(r),'XData',pos(1)+h.circle(:,1),'YData',pos(2)+h.circle(:,2),'FaceColor',color);
    set(h.fleet(r),'String',"R"+string(r)+"  "+state,'Color',color);
end
for j = 1:map.armCount
    idx = find(where=="A"+string(j),1);
    qty = 0;
    shade = h.empty;
    if ~isempty(idx)
        qty = p{idx,3};
        shade = h.palette(colorIndex(p{idx,1},h),:);
    end
    tile(h.orderTile(j),h.orderCount(j),qty,shade,ink);
    shade = h.empty;
    if scene.problem{j,2}>0
        shade = h.problemColor;
    end
    tile(h.problemTile(j),h.problemCount(j),scene.problem{j,2},shade,ink);
    mode = scene.arms(j,1);
    if mode=="idle"
        h.arm(j).FaceColor = h.muted;
    else
        h.arm(j).FaceColor = ink;
    end
    h.action(j).String = upper(mode);
    h.mode(j).String = mode;
    h.item(j).String = join(shortName(scene.arms(j,2:3),16),"    ");
end
for b = 1:numel(h.docks)
    list = find(where==h.docks(b));
    n = size(h.shipTile,2);
    for j = 1:n
        on = j<=numel(list);
        show(h.shipTile(b,j),on);
        show(h.shipCount(b,j),on);
        if on
            i = list(j);
            tile(h.shipTile(b,j),h.shipCount(b,j),p{i,3}, ...
                h.palette(colorIndex(p{i,1},h),:),ink);
        end
    end
    show(h.overflow(b),numel(list)>n);
    h.overflow(b).String = "+"+string(max(0,numel(list)-n));
end
if scene.truck
    h.dock.FaceColor = [0.83 0.94 0.90];
    h.truck.String = "At dock";
    h.truck.Color = [0.02 0.40 0.33];
else
    h.dock.FaceColor = h.empty;
    h.truck.String = "Away";
    h.truck.Color = h.muted;
end
sec = scene.timeS;
h.clock.String = sprintf('%02d:%02d:%02d',floor(sec/3600),floor(mod(sec,3600)/60),mod(sec,60));
total = sum(scene.counts);
h.total.String = string(total)+" boxes";
for k = 1:numel(scene.counts)
    h.value(k).String = string(scene.counts(k));
    w = 248*scene.counts(k)/max(1,total);
    h.bar(k).XData = 1518+[0 w w 0];
end
h.pending.String = string(numel(scene.pending));
if isfield(scene,'oversize')
    h = rap.drawOversize(h,scene.oversize);
end
end

function h = create(map,orders,robots)
L = rap.sceneLayout(map);
h.layout = L;
h.orders = orders;
h.scale = min([1100 1000]./L.size);
h.origin = [582 552]-(L.size+1)*h.scale/2;
h.slots = [map.slots.slotId];
h.feeds = reshape(map.feedNames.',1,[]);
h.ports = ["IN-"+string(1:size(L.inbound,1)) "RET" "HOLD"];
h.palette = [0 114 178;230 159 0;0 148 110;190 100 156;86 180 233;213 94 0;240 216 67;66 69 84]/255;
ink = [15 40 62]/255;
muted = [74 96 118]/255;
blue = [0 111 161]/255;
teal = [0 124 113]/255;
white = [1 1 1];
empty = [230 237 242]/255;
h.ink = ink;
h.muted = muted;
h.empty = empty;
h.alert = [204 30 45]/255;
h.problemColor = [149 62 99]/255;
s = h.scale;
fig = figure('Visible','off','Color',[242 246 249]/255,'Units','pixels', ...
    'Position',[10 10 1920 1080],'MenuBar','none','ToolBar','none','NumberTitle','off', ...
    'InvertHardcopy','off','PaperUnits','inches','PaperSize',[19.2 10.8], ...
    'PaperPosition',[0 0 19.2 10.8],'Resize','off');
h.figure = fig;
ax = axes('Parent',fig,'Units','normalized','Position',[0 0 1 1],'Visible','off', ...
    'XLim',[0 1920],'YLim',[0 1080],'YDir','normal','NextPlot','add','SortMethod','childorder');
h.axes = ax;
% A single patch per set of cells keeps the static artist count independent of rack size.
block(ax,[582 552],L.size*s+4,[0.73 0.79 0.83]);
block(ax,[582 552],L.size*s,white);
blocks(ax,screen(h,L.floor),[1 1]*s-1.5,[235 241 245]/255);
blocks(ax,screen(h,L.racks),[1 1]*s-2,[159 177 192]/255);
h.stock = blocks(ax,screen(h,L.slots),[0.84*s/L.levels-1.4 0.81*s],empty);
h.rackAlert = line(ax,NaN,NaN,'Color',h.alert,'LineWidth',1.9);
blocks(ax,screen(h,L.lanes),[1 1]*s-2,[224 170 79]/255);
blocks(ax,screen(h,L.lanes),[1 1]*s-5,[1 0.94 0.82]);
for k = 1:size(L.lanes,1)
    xy = screen(h,L.lanes(k,:));
    h.staged(k) = block(ax,xy,[1 1]*s*0.55,blue);
    h.feedAlert(k) = block(ax,xy,[1 1]*s*0.88,'none');
    set(h.feedAlert(k),'EdgeColor',h.alert,'LineWidth',2);
end
ports = [L.inbound;L.returns;L.hold];
for k = 1:size(ports,1)
    name = h.ports(k);
    color = [0.77 0.92 0.88];
    sign = -1;
    if name=="HOLD" || name=="RET"
        sign = 1;
        color = [0.91 0.86 0.96];
        if name=="RET"
            name = "RETURN";
            color = [1 0.84 0.82];
        end
    end
    pos = screen(h,ports(k,:));
    block(ax,pos,[1 1]*s-3,color);
    y = pos(2)+sign*(s/2+17);
    label(ax,pos(1)-4,y,name,16,ink,'right',true);
    h.portCount(k) = label(ax,pos(1)+4,y,"",18,ink,'left',true);
end
% Loading rows share a scale and preserve lexical pallet order.
h.docks = ["TRUCK" "OUT"];
rows = screen(h,[L.truck;L.out]);
width = L.size(1)*s;
capacity = min(L.capacity,floor((width-275)/60));
for k = 1:numel(h.docks)
    x = rows(k,1)-width/2;
    y = rows(k,2);
    band = block(ax,[x+width/2 y],[width-24 1.13*s],[0.88 0.94 0.98]);
    label(ax,x+30,y,h.docks(k),18,ink,'left',true);
    if k==1
        h.dock = band;
        h.truck = label(ax,x+width-32,y,"",18,ink,'right',true);
    end
    gap = (width-275)/capacity;
    for j = 1:capacity
        xx = x+116+(j-0.5)*gap;
        h.shipTile(k,j) = block(ax,[xx y],[gap-9 0.82*s],empty);
        h.shipCount(k,j) = label(ax,xx,y,"",21,ink,'center',true);
    end
    h.overflow(k) = label(ax,x+width-139,y,"",18,ink,'center',true);
end
angle = linspace(0,2*pi,45).';
unit = [cos(angle) sin(angle)];
for j = 1:map.armCount
    center = screen(h,L.arms(j,:));
    left = screen(h,L.order(j,:));
    right = screen(h,L.problem(j,:));
    line(ax,[left(1) right(1)],[center(2) center(2)],'Color',[0.65 0.73 0.79],'LineWidth',2);
    h.arm(j) = patch(ax,center(1)+unit(:,1)*s*0.54,center(2)+unit(:,2)*s*0.54,ink,'EdgeColor','none');
    label(ax,center(1),center(2),"A"+string(j),19,white,'center',true);
    h.action(j) = label(ax,center(1),center(2)-s*0.85,"",16,ink,'center',true);
    h.orderTile(j) = block(ax,left,[1.34 0.85]*s,empty);
    h.orderCount(j) = label(ax,left(1),left(2),"",21,ink,'center',true);
    label(ax,left(1),left(2)-s*0.85,"Order",16,muted,'center',false);
    h.problemTile(j) = block(ax,right,[1.34 0.85]*s,empty);
    h.problemCount(j) = label(ax,right(1),right(2),"",21,ink,'center',true);
    label(ax,right(1),right(2)-s*0.85,"Problem",16,muted,'center',false);
end
h.circle = unit*0.365*s;
for r = 1:robots
    h.robot(r) = patch(ax,h.circle(:,1),h.circle(:,2),ink,'EdgeColor','w','LineWidth',1);
    h.robotId(r) = label(ax,0,0,string(r),17,white,'center',true);
    h.cargo(r) = block(ax,[0 0],[1 1],blue);
end
h = counters(h,map,robots,blue,teal);
end

function h = counters(h,map,robots,blue,teal)
ax = h.axes;
ink = h.ink;
muted = h.muted;
empty = h.empty;
white = [1 1 1];
orders = h.orders;
% Inventory panel. Values, action names and status are readable without color.
block(ax,[1526 963],[722 178],ink);
block(ax,[1170 963],[10 178],[0.16 0.78 0.70]);
label(ax,1202,1011,"Warehouse overview",34,white,'left',true);
label(ax,1852,1011,"SIMULATION",16,[0.50 0.92 0.87],'right',true);
h.clock = label(ax,1202,931,"",49,white,'left',true);
label(ax,1852,950,"MODEL TIME",16,[0.72 0.82 0.89],'right',true);
label(ax,1852,921,"30x playback",18,white,'right',false);
block(ax,[1526 622],[722 468],white);
label(ax,1198,827,"Box inventory",24,ink,'left',true);
h.total = label(ax,1854,827,"",21,muted,'right',true);
keys = ["Awaiting arrival" "At intake" "On racks" "On robots" "At sorting lanes" ...
    "On order pallets" "On problem pallets" "Returned by robot" "Held for review" "Shipped"];
for k = 1:numel(keys)
    y = 782-(k-1)*41;
    label(ax,1198,y,keys(k),21,ink,'left',false);
    block(ax,[1642 y],[248 10],empty);
    color = blue;
    if k>=7
        color = muted;
    end
    if k==10
        color = teal;
    end
    h.bar(k) = block(ax,[1642 y],[248 10],color);
    h.value(k) = label(ax,1854,y,"",22,ink,'right',true);
end
block(ax,[1526 339],[722 66],[1 0.93 0.92]);
red = [0.67 0.09 0.12];
sym = block(ax,[1211 339],[20 20],'none');
set(sym,'EdgeColor',h.alert,'LineWidth',2);
label(ax,1240,339,"Pending recalls",21,red,'left',true);
h.pending = label(ax,1854,339,"",24,red,'right',true);
block(ax,[1526 160],[722 260],white);
gap = min(40,82/map.armCount);
for j = 1:map.armCount
    y = 260-(j-1)*gap;
    label(ax,1198,y,"Arm "+string(j),19,ink,'left',true);
    h.mode(j) = label(ax,1310,y,"",20,teal,'left',true);
    h.item(j) = label(ax,1450,y,"",18,ink,'left',false);
end
line(ax,[1198 1854],[195 195],'Color',empty,'LineWidth',1);
for r = 1:robots
    h.fleet(r) = label(ax,1198+655*(r-1)/robots,169,"",17,ink,'left',true);
end
label(ax,1198,123,"Orders",18,ink,'left',true);
limit = 18;
for i = 1:min(limit,numel(orders))
    col = mod(i-1,6);
    row = floor((i-1)/6);
    x = 1318+col*94;
    y = 123-row*26;
    if i==limit && numel(orders)>limit
        label(ax,x,y,"+"+string(numel(orders)-limit+1),17,ink,'left',true);
        break
    end
    block(ax,[x y],[17 17],h.palette(mod(i-1,size(h.palette,1))+1,:));
    label(ax,x+16,y,shortName(orders(i),6),17,ink,'left',false);
end
label(ax,1198,48,"Arm, pallet and dock positions are schematic.",16,muted,'left',false);
end

function ids = shortName(ids,n)
long = strlength(ids)>n;
if any(long)
    ids(long) = extractBefore(ids(long),n-1)+"..";
end
end

function c = colorIndex(ids,h)
% Both box and pallet IDs have an order prefix and a final numbered suffix.
[~,c] = ismember(regexprep(ids,'-[^-]+$',''),h.orders);
c = 1+mod(max(1,c)-1,size(h.palette,1));
end

function p = screen(h,xy)
p = h.origin+h.scale*xy;
end

function tile(body,number,count,shade,ink)
body.FaceColor = shade;
foreground = ink;
if shade*[0.21;0.72;0.07]<0.51
    foreground = [1 1 1];
end
set(number,'String',string(count),'Color',foreground);
end

function h = label(ax,x,y,str,sz,color,align,bold)
weight = 'normal';
if bold
    weight = 'bold';
end
h = text(ax,x,y,str,'FontName','Segoe UI','FontUnits','points','FontSize',sz*72/100, ...
    'Interpreter','none','Color',color,'VerticalAlignment','middle','HorizontalAlignment',align, ...
    'FontWeight',weight,'Clipping','off');
end

function h = block(ax,p,dims,color)
h = patch(ax,'XData',p(1)+dims(1)*[-1 1 1 -1]/2,'YData',p(2)+dims(2)*[-1 -1 1 1]/2, ...
    'FaceColor',color,'EdgeColor','none');
end

function h = blocks(ax,p,dims,color)
x = p(:,1)+dims(1)*[-1 1 1 -1]/2;
y = p(:,2)+dims(2)*[-1 -1 1 1]/2;
h = patch(ax,'Vertices',[x(:) y(:)],'Faces',reshape(1:numel(x),[],4), ...
    'FaceColor','flat','FaceVertexCData',repmat(color,size(p,1),1),'EdgeColor','none');
end

function move(h,p,dims)
set(h,'XData',p(1)+dims(1)*[-1 1 1 -1]/2,'YData',p(2)+dims(2)*[-1 -1 1 1]/2);
end

function border(handle,pos,dims)
x = pos(:,1)+dims(1)*[-1 1 1 -1 -1 NaN]/2;
y = pos(:,2)+dims(2)*[-1 -1 1 1 -1 NaN]/2;
set(handle,'XData',reshape(x.',1,[]),'YData',reshape(y.',1,[]));
end

function show(handle,yes)
if yes
    handle.Visible = 'on';
else
    handle.Visible = 'off';
end
end
