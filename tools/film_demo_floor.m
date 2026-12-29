function [draw,fig] = film_demo_floor(shot,w,t,chapter)
%FILM_DEMO_FLOOR Render an overview, a carrier corridor or an oversize replay.
% Inputs are a checked B20 rehearsal and its ordered model seconds. Return
% an update function and the invisible figure used for local frame export.
% All custody states come from the latest complete tick. Only travel is continuous.
if shot=="aisle"
    [draw,fig] = aisle(w,t,chapter);
else
    ticks = 0:ceil(max(t));
    scenes = rap.warehouseScene(w,ticks);
    aisleFrames = rap.demoAisle(w.oversize,ticks);
    for j = 1:numel(ticks)
        scenes(j).oversize = aisleFrames(j);
    end
    if shot=="cart"
        [draw,fig] = cart(w,scenes,t,chapter);
    else
        [draw,fig] = overview(w,scenes,t,chapter);
    end
end
end

function [draw,fig] = overview(w,scenes,t,chapter)
titles = ["Inventory starts at the receiving doors" "Two-way supply starts at arm A1" ...
    "The first oversize load is recalled" "E1 collects an urgent order" ...
    "The express cart enters its reserved route" "A recall arrives before its carton" ...
    "R2 stops and another robot takes the job" "E1 reaches the outbound point" ...
    "K4 stops and an aisle cell closes" "E1 returns to its dock" ...
    "A1 stops as a sealed carton is recalled" "Order O01 is cancelled" ...
    "All three ordinary recalls are complete" "The receiving arm U1 recovers" ...
    "K4 recovers and the aisle reopens" "The outbound arm A1 recovers" ...
    "The last active pallet reaches outbound" "Robot R6 pauses for 120 seconds" ...
    "The ordinary fleet is available again" "The first loading window opens" ...
    "The urgent pallet enters the truck" "The next pallet follows" ...
    "Five order pallets are on board" "The first truck departs" ...
    "A second loading window opens" "The final oversize load is on board" ...
    "The last oversize load departs"];
assert(numel(titles)==max(chapter));
ids = [w.orders.orderId];
h = rap.drawWarehouse(w.map,ids,scenes(1));
fig = h.figure;
width = round(fig.PaperSize(1)*100);
scale = min(1872/width,819/1080);
for tx = findall(fig,'Type','text').'
    tx.FontSize = max(7,tx.FontSize*scale);
end
for a = findall(fig,'Type','axes').'
    p = a.Position.*[width 1080 width 1080];
    a.Position = (p*scale+[24 129 0 0])./[1920 1080 1920 1080];
end
fig.Position = [10 10 1920 1080];
fig.PaperSize = [19.2 10.8];
fig.PaperPosition = [0 0 19.2 10.8];
fig.Color = [243 247 249]/255;
vehicle = rap.demoTravel(w.oversize.legs,w.oversize.map.centerMm(w.oversize.map.in),t);
ui = overlay(fig,"01     /     WAREHOUSE",t,chapter);
draw = @update;
    function update(k)
        s = atTime(scenes,t(k));
        s.oversize.centerMm = vehicle(k);
        h = rap.drawWarehouse(w.map,ids,s,h);
        note = sprintf('Ordinary boxes shipped    %d / %d       |       Oversize loads shipped    %d / %d', ...
            s.counts(end),numel(w.ids),s.oversize.sent,numel(w.oversize.items));
        setTitles(ui,k,t(k),titles(chapter(k)),note);
    end
end

function s = atTime(scenes,t)
i = 1+floor(t);
s = scenes(i);
fraction = t-floor(t);
if fraction>0
    b = scenes(i+1);
    u = cell2mat(s.robots(:,1:2));
    v = cell2mat(b.robots(:,1:2));
    assert(all(sum(abs(u-v),2)<=1),'film:Path','Nonadjacent fleet samples.');
    s.robots(:,1:2) = num2cell(u+fraction*(v-u));
    s.cart.anchor = s.cart.anchor+fraction*(b.cart.anchor-s.cart.anchor);
end
end

function [draw,fig] = cart(w,scenes,t,chapter)
[fig,ax,p] = panel();
ui = overlay(fig,"02     /     EXPRESS CART",t,chapter);
zone = w.map.express;
lo = min(zone.positions,[],1);
hi = max(zone.positions,[],1)+max(zone.offset,[],1);
pitch = min(1540/(hi(2)-lo(2)+1),548/(hi(1)-lo(1)+1));
middle = (lo+hi)/2;
xy = @(v) [960 548]+pitch*(v(:,[2 1])-middle([2 1])).*[1 -1];
faint = [225 234 241]/255;
for x = lo(1):hi(1)
    for y = lo(2):hi(2)
        center = xy([x y]);
        shade = faint;
        if ~w.map.walkable(y,x)
            shade = [144 167 183]/255;
        end
        rect(ax,center,[1 1]*pitch-3,shade);
    end
end
pos = w.cartTrace.moves(:,2:3);
nodes = [zone.dock;pos]+mean(zone.offset,1);
route = xy(nodes);
line(ax,route(:,1),route(:,2),'LineStyle','--','LineWidth',2,'Color',[113 155 173]/255);
tag = [zone.dock;zone.out]+mean(zone.offset,1);
home = xy(tag);
labels = ["E-DOCK" "E-OUT"];
for dockIndex = 1:2
    rect(ax,home(dockIndex,:),[1 1]*2*pitch,p.cold,'none',p.blue,1.8);
    side = 2*dockIndex-3;
    edge = home(dockIndex,1)+side*pitch;
    line(ax,[edge edge+side*32],[1 1]*home(dockIndex,2),'Color',p.muted,'LineWidth',1.5);
    label(ax,edge+side*115,home(dockIndex,2),labels(dockIndex),15,p.ink,'center');
end
n = size(scenes(1).robots,1);
robots = gobjects(1,n);
ids = gobjects(1,n);
for k = 1:n
    robots(k) = line(ax,NaN,NaN,'Marker','o','MarkerSize',24,'LineWidth',1.8, ...
        'MarkerEdgeColor','w','MarkerFaceColor',p.muted);
    ids(k) = label(ax,-100,-100,"R"+k,11,p.white,'center');
end
trail = line(ax,NaN,NaN,'Color',p.teal,'LineWidth',4);
body = rect(ax,[0 0],[1.94 1.94]*pitch,p.ink,'-',p.white,2.5);
bin = rect(ax,[0 0],[1.44 .8]*pitch,p.gold);
who = label(ax,0,0,"E1",19,p.white,'center');
qty = label(ax,0,0,"",15,p.ink,'center');
label(ax,107,910,"RESERVED FOOTPRINT",14,p.muted);
label(ax,107,867,"2 x 2 cells",21,p.ink);
label(ax,619,910,"URGENT PALLET",14,p.muted);
assert(size(w.cartTrace.cycles,1)==1,'film:Cart','Expected one express pallet.');
label(ax,619,867,w.pallets(w.cartTrace.cycles(1,2)).palletId,21,p.ink);
label(ax,1101,910,"CART LOAD",14,p.muted);
loadText = label(ax,1101,867,"",21,p.ink);
label(ax,1526,910,"CART TRAVEL",14,p.muted);
label(ax,1526,867,compose("%d s / step",zone.moveS),21,p.ink);
label(ax,107,204,"Intake",15,p.ink);
label(ax,1798,204,"Outbound",15,p.ink,'right');
label(ax,954,204,"Dashed line   /   cart route      +      Dots   /   nearby mobile robots",14,p.muted,'center');
words = ["The dedicated cart waits at E-DOCK" "The first urgent carton arrives" ...
    "Receiving loads the first carton" "The second carton joins the pallet" ...
    "A full urgent pallet leaves the dock" "E1 waits for its next reserved step" ...
    "The next reserved step starts" "The cart waits at E-OUT" ...
    "The pallet is transferred to outbound" "E1 is back at the receiving doors" ...
    "The urgent pallet completes conveyance"];
assert(numel(words)==max(chapter));
draw = @update;
    function update(k)
        now = t(k);
        scene = atTime(scenes,now);
        a = rap.cartScene(zone,w.cartTrace,now);
        assert(max(abs(a.anchor-scene.cart.anchor))<1e-8,'film:Cart','Unmatched anchor.');
        center = xy(a.anchor+mean(zone.offset,1));
        u = find(w.cartTrace.moves(:,1)+zone.moveS<=now,1,'last');
        if isempty(u)
            u = 0;
        end
        trace = [route(1:u+1,:);center];
        set(trail,'XData',trace(:,1),'YData',trace(:,2));
        for j = 1:n
            v = cell2mat(scene.robots(j,1:2));
            if all(v>=lo & v<=hi)
                point = xy(v);
                color = p.muted;
                if scene.robots{j,4}
                    color = p.red;
                end
                set(robots(j),'XData',point(1),'YData',point(2),'MarkerFaceColor',color);
                ids(j).Position = point;
            else
                robots(j).XData = NaN;
                ids(j).Position = [-100 -100];
            end
        end
        count = 0;
        deck = find(string(scene.pallets(:,2))==zone.id,1);
        if ~isempty(deck)
            count = scene.pallets{deck,3};
        end
        move(body,center);
        move(bin,center-[0 .24*pitch]);
        who.Position = center+[0 .52*pitch];
        qty.Position = center-[0 .24*pitch];
        qty.String = string(count);
        if count==1
            loadText.String = "1 carton";
        else
            loadText.String = compose("%d cartons",count);
        end
        note = sprintf('Executed steps    %02d / %02d       |       Occupied area    %d cells', ...
            u,size(pos,1),size(zone.offset,1));
        setTitles(ui,k,now,words(chapter(k)),note);
    end
end

function [draw,fig] = aisle(w,t,chapter)
[fig,ax,p] = panel();
ui = overlay(fig,"03     /     OVERSIZE AISLE",t,chapter);
side = w.oversize;
m = side.map;
ticks = rap.demoAisle(side,0:ceil(max(t)));
y = rap.demoTravel(side.legs,m.centerMm(m.in),t);
gain = 1680/diff(m.boundsMm(3:4));
project = @(a) 120+(a-m.boundsMm(3))*gain;
Y = 562;
width = diff(m.boundsMm(1:2))*gain;
rect(ax,[960 Y],[1680 width],[220 232 240]/255);
for pos = [-1 1]
    line(ax,[120 1800],Y+pos*width/2+[0 0],'Color',p.ink,'LineWidth',2);
end
line(ax,[120 1800],[Y Y],'LineStyle','--','Color',[120 155 174]/255,'LineWidth',1.3);
line(ax,[120 1800],[280 280],'Color',p.edge,'LineWidth',1.6);
for i = 1:numel(m.places)
    x = project(m.yMm(i));
    fill = p.white;
    if ismember(i,[m.in m.out m.ret])
        fill = p.cold;
    end
    rect(ax,[x 769],[115 68],fill,'-',p.edge,1.1);
    label(ax,x,769,m.places(i),13,p.ink,'center');
    line(ax,[x x],[727 690],'Color',p.muted,'LineWidth',1.4);
    label(ax,x,667,sprintf('%.1f m',m.yMm(i)/1000),12,p.muted,'center');
end
for i = 0:floor(diff(m.boundsMm(3:4))/1000)
    x = project(1000*i+m.boundsMm(3));
    line(ax,[x x],[273 289],'Color',p.muted,'LineWidth',1.2);
    label(ax,x,243,string(i),12,p.muted,'center');
end
label(ax,120,910,"MOBILE BASE",14,p.muted);
label(ax,120,868,m.name+"  /  model",21,p.ink);
label(ax,589,910,"LOAD FOOTPRINT",14,p.muted);
label(ax,589,868,sprintf('%d x %d mm',m.itemLimit(1:2)),21,p.ink);
label(ax,1107,910,"VEHICLE CENTER",14,p.muted);
value = label(ax,1107,868,"",21,p.ink);
label(ax,1536,910,"REQUEST",14,p.muted);
state = label(ax,1536,868,"",21,p.ink);
label(ax,120,189,"Position along the fenced corridor (m)",14,p.muted);
label(ax,1800,189,sprintf('Clear width %.1f m',width/(gain*1000)),14,p.muted,'right');
base = rect(ax,[0 0],gain*m.vehicleMm(1:2),p.ink,'-',p.white,1.8);
cargo = rect(ax,[0 0],gain*m.itemLimit(1:2),p.gold,'-',p.ink,2);
tag = label(ax,0,0,"",16,p.ink,'center');
leader = line(ax,[0 0],[Y-83 280],'Color',p.teal,'LineWidth',1.7);
marker = line(ax,0,280,'Marker','o','MarkerSize',9,'MarkerFaceColor',p.teal,'Color',p.white);
words = ["A separate corridor takes the oversize loads" "IT001 enters the pickup bay" ...
    "The carrier moves toward O-OUT" "Unloading starts at the last dock" ...
    "A recall arrives during unloading" "The committed drop is complete" ...
    "The carrier moves toward O-RET" "The return transfer starts" ...
    "IT001 reaches the return bay" "Pickup of IT002 begins"];
assert(numel(words)==max(chapter));
draw = @update;
    function update(k)
        now = t(k);
        a = ticks(floor(now)+1);
        center = [project(y(k)) Y];
        move(base,center);
        move(cargo,center);
        tag.Position = center;
        tag.String = "EMPTY";
        tag.Color = p.white;
        cargo.Visible = 'off';
        if a.load>0
            cargo.Visible = 'on';
            tag.String = "IT001";
            tag.Color = p.ink;
        end
        set(leader,'XData',[center(1) center(1)]);
        marker.XData = center(1);
        value.String = compose("%.2f m",y(k)/1000);
        state.String = "No recall";
        state.Color = p.ink;
        if a.asks
            state.String = "Return IT001";
            state.Color = p.red;
        elseif a.counts(m.ret)
            state.String = "Completed";
            state.Color = p.teal;
        end
        note = sprintf('At intake    %d        |        On carrier    %d        |        Returned    %d        |        At outbound    %d', ...
            a.counts(m.in),a.load,a.counts(m.ret),a.counts(m.out));
        setTitles(ui,k,now,words(chapter(k)),note);
    end
end

function [fig,ax,p] = panel()
p = colors();
fig = figure('Visible','off','Units','pixels','Position',[10 10 1920 1080], ...
    'MenuBar','none','ToolBar','none','NumberTitle','off','Color',p.paper, ...
    'PaperUnits','inches','PaperSize',[19.2 10.8],'PaperPosition',[0 0 19.2 10.8],'InvertHardcopy','off');
ax = canvas(fig);
end

function p = colors()
p = struct('ink',[15 39 59]/255,'paper',[245 249 251]/255,'white',[1 1 1], ...
    'teal',[0 119 123]/255,'mint',[106 230 206]/255,'cold',[195 231 227]/255, ...
    'blue',[56 127 166]/255,'muted',[78 109 134]/255,'edge',[171 194 207]/255, ...
    'red',[179 50 41]/255,'gold',[255 194 85]/255);
end

function ax = canvas(fig)
ax = axes('Parent',fig,'Position',[0 0 1 1],'XLim',[0 1920],'YLim',[0 1080], ...
    'Visible','off','NextPlot','add','SortMethod','childorder','Color','none');
end

function ui = overlay(fig,title,t,chapters)
p = colors();
ax = canvas(fig);
rect(ax,[960 1024],[1920 112],p.ink);
rect(ax,[960 56],[1920 112],p.ink);
label(ax,42,1041,title,13,p.mint);
label(ax,42,1006,"SYNTHETIC B20",13,p.white);
line(ax,[366 366],[994 1056],'Color',[0.29 0.50 0.59],'LineWidth',1.3);
ui.title = label(ax,399,1024,"",23,p.white);
label(ax,1868,1047,"MODEL CLOCK",11,p.mint,'right');
ui.clock = label(ax,1868,1007,"",21,p.white,'right');
ui.note = label(ax,46,74,"",15,p.white);
label(ax,1868,74,"VARIABLE PLAYBACK SPEED",12,p.mint,'right');
ui.path = linspace(46,1868,numel(t));
line(ax,ui.path([1 end]),[31 31],'Color',[0.28 0.47 0.56],'LineWidth',2.8);
ui.progress = line(ax,[46 46],[31 31],'Color',p.mint,'LineWidth',2.8);
for j = find([true diff(chapters)>0])
    line(ax,[1 1]*ui.path(j),[24 38],'Color',p.edge,'LineWidth',1.2);
end
ui.dot = line(ax,46,31,'Marker','o','MarkerSize',8,'MarkerFaceColor',p.gold,'Color',p.ink);
end

function setTitles(u,i,t,name,detail)
u.title.String = name;
u.clock.String = sprintf('%06.1f s',t);
u.note.String = detail;
u.dot.XData = u.path(i);
u.progress.XData = u.path([1 i]);
end

function item = label(ax,x,y,s,pt,color,align)
if nargin<7
    align = 'left';
end
item = text(ax,x,y,s,'FontName','Arial','FontSize',pt,'Interpreter','none','Color',color, ...
    'FontWeight','bold','HorizontalAlignment',align,'VerticalAlignment','middle');
end

function obj = rect(ax,center,dims,face,style,edge,thick)
if nargin<5
    style = 'none';
    edge = 'none';
    thick = 1;
end
obj = patch(ax,zeros(1,4),zeros(1,4),face,'LineStyle',style,'EdgeColor',edge, ...
    'LineWidth',thick,'UserData',dims);
move(obj,center);
end

function move(obj,center)
d = obj.UserData/2;
set(obj,'XData',center(1)+d(1)*[-1 1 1 -1],'YData',center(2)+d(2)*[-1 -1 1 1]);
end
