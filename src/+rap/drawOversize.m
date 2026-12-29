function h = drawOversize(h,s)
%DRAWOVERSIZE Add an independent panel without moving any ordinary floor artist.
%   Inputs - Plot handles and one side-aisle snapshot.
%   Outputs - Updated dedicated-lane panel handles.
%   Units - mm and pixels.
%   Errors - No named project error is declared here.
m = s.map;
if ~isfield(h,'aisle')
    width = 300;
    original = h.figure.Position;
    total = original(3)+width;
    h.figure.Position = [original(1:2) total original(4)];
    h.figure.PaperSize = [total original(4)]/100;
    h.figure.PaperPosition = [0 0 total original(4)]/100;
    for axisHandle = findall(h.figure,'Type','axes').'
        axisHandle.Position = axisHandle.Position.*[original(3)/total 1 original(3)/total 1];
    end
    a = axes('Parent',h.figure,'Units','normalized','Position',[original(3)/total 0 width/total 1], ...
        'XLim',[0 width],'YLim',[0 original(4)],'Visible','off','NextPlot','add','SortMethod','childorder');
    navy = [22 48 71]/255;
    ink = [58 87 112]/255;
    teal = [0 117 119]/255;
    patch(a,[0 width width 0],[0 0 1080 1080],'w','EdgeColor','none');
    patch(a,[0 width width 0],[996 996 1080 1080],navy,'EdgeColor','none');
    line(a,[0 0],[0 1080],'LineWidth',4,'Color',navy);
    titleAt(a,22,1038,"OVERSIZE",16,[1 1 1]);
    titleAt(a,179,1038,m.name,12,[0.57 0.81 0.86]);
    h.aisle.scale = 727/(m.boundsMm(4)-m.boundsMm(3));
    h.aisle.base = 205;
    h.aisle.x = 95;
    titleAt(a,26,962,"DEDICATED AISLE",12,ink);
    patch(a,[30 160 160 30],[205 205 932 932],[0.88 0.92 0.95],'EdgeColor','none');
    line(a,[95 95],[205 932],'Color',[0.67 0.76 0.82],'LineStyle','--','LineWidth',1.5);
    for i = 1:numel(m.places)
        y = h.aisle.base+h.aisle.scale*m.yMm(i);
        line(a,[160 174],[y y],'Color',ink,'LineWidth',1.5);
        rect = patch(a,[175 280 280 175],y+[-19 -19 19 19],[0.88 0.92 0.95],'EdgeColor','none');
        if any(i==[m.in m.ret m.out])
            rect.FaceColor = [0.78 0.90 0.89];
        end
        titleAt(a,182,y,m.places(i),10,ink);
        h.aisle.qty(i) = titleAt(a,253,y,"",12,navy);
    end
    h.aisle.body = patch(a,NaN,NaN,teal,'EdgeColor',navy,'LineWidth',1.4);
    h.aisle.load = titleAt(a,95,205,"",10,[1 1 1]);
    h.aisle.load.HorizontalAlignment = 'center';
    labels = ["Waiting outside" "Open recalls" "Shipped" "Manual intake"];
    for j = 1:numel(labels)
        titleAt(a,26,198-40*j,labels(j),12,ink);
        h.aisle.value(j) = titleAt(a,248,198-40*j,"",13,navy);
    end
end
for i = 1:numel(s.counts)
    h.aisle.qty(i).String = string(s.counts(i));
end
q = [s.outside s.asks s.sent s.manual];
for j = 1:numel(q)
    h.aisle.value(j).String = string(q(j));
end
xy = [h.aisle.x h.aisle.base+h.aisle.scale*s.centerMm];
extent = m.vehicleMm(1:2);
h.aisle.load.String = "0";
if s.load
    extent = m.itemLimit(1:2);
    h.aisle.load.String = "1";
end
halves = h.aisle.scale*extent/2;
h.aisle.body.XData = xy(1)+halves(2)*[-1 1 1 -1];
h.aisle.body.YData = xy(2)+halves(1)*[-1 -1 1 1];
h.aisle.load.Position = xy;
end

function obj = titleAt(ax,x,y,value,point,color)
obj = text(ax,x,y,value,'Interpreter','none','FontName','Arial','FontSize',point, ...
    'FontWeight','bold','Color',color,'VerticalAlignment','middle');
end
