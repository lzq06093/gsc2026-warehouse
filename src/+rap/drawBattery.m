function h = drawBattery(h,m,b,xy)
%DRAWBATTERY One numeric readout per robot. Plus marks charging at home.
%   Inputs - Current plot handles, map, energy state and projected positions.
%   Outputs - Updated charge and lockout indicators.
%   Units - energy units, percent and pixels.
%   Errors - No named project error is declared here.
if ~isfield(h,'gauge')
    for j = 1:numel(b.level)
        h.gauge(j) = text(h.axes,0,0,"",'FontName','Arial','FontSize',8.5, ...
            'FontWeight','bold','HorizontalAlignment','center','Interpreter','none', ...
            'BackgroundColor','white','Margin',0.4);
    end
end
for j = 1:numel(b.level)
    label = h.gauge(j);
    if b.retired(j)
        label.Visible = 'off';
        continue
    end
    label.Visible = 'on';
    label.Position = xy(j,:)-[0 20];
    label.String = string(floor(100*b.level(j)/m.battery.capacity))+"%";
    label.Color = h.base;
    if b.charging(j)
        label.String = "+"+label.String;
        label.Color = [0 0.41 0.30];
    elseif b.level(j)<=m.battery.low
        label.Color = h.alert;
    end
end
end
