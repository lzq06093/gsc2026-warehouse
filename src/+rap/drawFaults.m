function h = drawFaults(h,s,xy)
%DRAWFAULTS Overlay blocked cells, equipment crosses and help count.
%   Inputs - Plot handles, current scene and projected robot positions.
%   Outputs - Updated closures, fault marks and assistance totals.
%   Units - pixels and counts.
%   Errors - No named project error is declared here.
f = s.faults;
ink = [0.69 0.15 0.07];
if ~isfield(h,'incident')
    h.incident.cells = patch(h.axes,NaN,NaN,[1 0.80 0.54],'EdgeColor',ink, ...
        'LineWidth',1.2,'FaceAlpha',0.72);
    h.incident.slashes = line(h.axes,NaN,NaN,'Color',ink,'LineWidth',2.6);
    h.incident.cross = line(h.axes,NaN,NaN,'Marker','x','MarkerSize',11,'LineStyle','none', ...
        'LineWidth',3,'Color',ink);
    h.incident.count = text(h.axes,1650,953,"",'FontName','Arial','FontSize',13, ...
        'HorizontalAlignment','center','Color',ink,'FontWeight','bold','Interpreter','none');
end
a = h.origin+f.cells*h.scale;
w = 0.46*h.scale;
x = a(:,1)+w*[-1 1 1 -1];
y = a(:,2)+w*[-1 -1 1 1];
if isempty(a)
    x = NaN;
    y = NaN;
end
set(h.incident.cells,'XData',x.','YData',y.');
u = a(:,1)+0.7*w*[-1 1 NaN];
v = a(:,2)+0.7*w*[-1 1 NaN];
set(h.incident.slashes,'XData',reshape(u.',1,[]),'YData',reshape(v.',1,[]));
positions = [xy;h.armXY];
if isfield(h,'carrier')
    positions(end+1,:) = h.origin+(s.cart.anchor+[0.5 0.5])*h.scale;
    if f.gone(end)
        set([h.carrier.body h.carrier.deck h.carrier.mark h.carrier.tag h.carrier.qty],'Visible','off');
    else
        set([h.carrier.body h.carrier.deck h.carrier.tag h.carrier.qty],'Visible','on');
    end
end
for j = 1:numel(h.robot)
    if f.gone(j)
        set([h.robot(j) h.robotId(j) h.cargo(j)],'Visible','off');
        h.fleet(j).String = "retired";
    else
        set([h.robot(j) h.robotId(j)],'Visible','on');
    end
end
for j = find(f.down(numel(h.robot)+(1:numel(h.arm))))
    h.arm(j).FaceColor = h.alert;
    h.reach(j).XData = h.armXY(j,1);
    h.reach(j).YData = h.armXY(j,2);
end
for j = 1:numel(h.action)
    if f.down(numel(h.robot)+numel(h.arm)-numel(h.action)+j)
        h.action(j).String = "DOWN";
        h.item(j).String = "";
    end
end
positions = positions(f.down & ~f.gone,:)+[15 15];
set(h.incident.cross,'XData',positions(:,1),'YData',positions(:,2));
h.incident.count.String = "HELP CALLS   "+string(f.calls);
end
