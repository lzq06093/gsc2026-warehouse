function h = drawCart(h,s)
%DRAWCART Show the two-by-two carrier, a separate pallet and the live count.
%   Inputs - Plot handles and a scene with a cart state.
%   Outputs - Updated vehicle footprint, pallet and load label.
%   Units - cells and pixels.
%   Errors - No named project error is declared here.
if ~isfield(h,'carrier')
    h.carrier.body = patch(h.axes,NaN,NaN,h.base,'EdgeColor','w','LineWidth',1.8);
    h.carrier.deck = patch(h.axes,NaN,NaN,[1 0.80 0.35],'EdgeColor','w','LineWidth',1.1);
    h.carrier.tag = caption(h.axes,12,[1 1 1]);
    h.carrier.qty = caption(h.axes,12,h.base);
    h.carrier.mark = line(h.axes,NaN,NaN,'LineStyle','none','Marker','^','MarkerEdgeColor',h.base, ...
        'MarkerFaceColor','w','MarkerSize',7,'LineWidth',1.2);
end
a = s.cart;
center = h.origin+(a.anchor+[0.5 0.5])*h.scale;
state = "E1";
if a.moving
    state = state+"  >";
end
count = 0;
ix = find(string(s.pallets(:,2))==a.id,1);
if ~isempty(ix)
    count = s.pallets{ix,3};
end
shape(h.carrier.body,center,h.scale*[1.94 1.94]);
shape(h.carrier.deck,center-h.scale*[0 0.2],h.scale*[1.2 0.8]);
set(h.carrier.tag,'String',state,'Position',center+h.scale*[0 0.55]);
set(h.carrier.qty,'String',string(count),'Position',center-h.scale*[0 0.2]);
h.carrier.mark.Visible = 'off';
if count>0
    set(h.carrier.mark,'XData',center(1)-0.40*h.scale,'YData',center(2)-0.2*h.scale,'Visible','on');
end
h.carrier.body.UserData = a;
end

function shape(obj,p,size)
set(obj,'XData',p(1)+size(1)*[-1 1 1 -1]/2,'YData',p(2)+size(2)*[-1 -1 1 1]/2);
end

function obj = caption(ax,sz,ink)
obj = text(ax,0,0,"",'FontSize',sz,'FontWeight','bold','FontName','Arial','Interpreter','none', ...
    'Color',ink,'VerticalAlignment','middle','HorizontalAlignment','center');
end
