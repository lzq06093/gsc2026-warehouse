function h = drawPriority(h,s,stock,queues,staged)
%DRAWPRIORITY Mark service classes with distinct symbols on the live floor.
%   Inputs - Plot handles, current priority state and three displayed inventory lists.
%   Outputs - Updated service-class symbols.
%   Units - unitless class ranks and pixels.
%   Errors - No named project error is declared here.
r = s.priority;
names = ["urgent" "timed" "official"];
if ~isfield(h,'service')
    w = 278;
    bounds = h.figure.Position;
    wide = bounds(3)+w;
    h.figure.Position = [bounds(1:2) wide bounds(4)];
    h.figure.PaperSize = [wide bounds(4)]/100;
    h.figure.PaperPosition = [0 0 wide bounds(4)]/100;
    h.axes.Position = [0 0 bounds(3)/wide 1];
    panel = axes('Parent',h.figure,'Units','normalized','Position',[bounds(3)/wide 0 w/wide 1], ...
        'XLim',[0 w],'YLim',[0 bounds(4)],'Visible','off','NextPlot','add','SortMethod','childorder');
    patch(panel,[0 w w 0],[0 0 996 996],'w','EdgeColor','none');
    patch(panel,[0 w w 0],[996 996 1080 1080],h.base,'EdgeColor','none');
    label(panel,25,1038,"PRIORITY",17,[1 1 1]);
    label(panel,25,952,"NEXT FIVE PALLETS",14,h.base);
    for k = 1:5
        y = 884-(k-1)*78;
        label(panel,25,y,string(k),13,h.idle);
        h.service.next(k) = label(panel,58,y,"",13,h.base);
        h.service.tier(k) = label(panel,58,y-26,"",11,h.active);
    end
    label(panel,25,448,"SERVICE CLASS",14,h.base);
    shape = ["^" "d" "s"];
    for k = 1:numel(names)
        args = {'LineStyle','none','Marker',shape(k),'MarkerFaceColor','w', ...
            'MarkerEdgeColor',h.base,'LineWidth',1.1};
        line(panel,36,453-61*k,args{:},'MarkerSize',10);
        label(panel,62,453-61*k,upper(names(k)),12,h.base);
        h.service.mark(k) = line(h.axes,NaN,NaN,args{:},'MarkerSize',5);
    end
    label(panel,25,151,"TIMED AT LEVEL 1",12,h.idle);
    h.service.promoted = label(panel,25,100,"",20,h.active);
end
for k = 1:5
    h.service.next(k).String = "-";
    h.service.tier(k).String = "";
    if k<=numel(r.waiting)
        id = r.waiting(k);
        group = find(arrayfun(@(o) startsWith(id,o+"-"),h.orders),1);
        h.service.next(k).String = id;
        h.service.tier(k).String = upper(r.classes(group))+"   /   "+string(r.levels(group));
    end
end
h.service.promoted.String = string(nnz(r.levels==1 & r.classes=="timed"));
% Multi-box tiles retain the count in the middle. Offset symbols by class.
ids = [stock;queues;staged];
xy = [h.slotXY;h.beltXY;h.feedXY];
for k = 1:numel(names)
    groups = h.orders(r.classes==names(k))+"-";
    mask = false(size(ids));
    chosen = false(size(s.boxes,1),1);
    for prefix = groups
        mask = mask | startsWith(ids,prefix);
        chosen = chosen | startsWith(s.boxes(:,1),prefix);
    end
    pts = xy(mask,:);
    lab = ids(mask);
    at = s.boxes(chosen,2);
    for i = 1:numel(h.cargo)
        if any(s.robots{i,3}==s.boxes(chosen,1))
            add(h.cargo(i),s.robots{i,3},[0 0]);
        end
    end
    for i = 1:numel(h.ports)
        if any(at==h.ports(i))
            add(h.port(i),h.ports(i),[9*(k-2) 10]);
        end
    end
    for i = 1:numel(h.order)
        if any(at==s.problem{i,1})
            add(h.problem(i),s.problem{i,1},[10*(k-2) 14]);
        end
        p = find(string(s.pallets(:,2))=="A"+string(i),1);
        if ~isempty(p) && any(at==s.pallets{p,1})
            add(h.order(i),s.pallets{p,1},[17 8]);
        end
    end
    for i = 1:numel(h.dockNames)
        list = find(string(s.pallets(:,2))==h.dockNames(i));
        for j = 1:min(numel(list),h.layout.capacity)
            id = s.pallets{list(j),1};
            if any(at==id)
                add(h.dock(i,j),id,[12 8]);
            end
        end
    end
    set(h.service.mark(k),'XData',pts(:,1),'YData',pts(:,2),'UserData',lab);
end

    function add(obj,key,delta)
        pts(end+1,:) = [mean(obj.XData) mean(obj.YData)]+delta;
        lab(end+1,1) = key;
    end
end

function p = label(ax,x,y,value,sz,ink)
p = text(ax,x,y,value,'Color',ink,'FontSize',sz,'FontWeight','bold','FontName','Arial','Interpreter','none');
end
