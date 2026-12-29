function drawWalkthrough(file,initial,last,erc)
%DRAWWALKTHROUGH Render the admission and final placement in one pallet frame.
%   Inputs - Output path, starting prisms, restored pose and planned cost.
%   Outputs - No value. Writes the paired three-dimensional illustration.
%   Units - mm and expected moves.
%   Errors - Local identifiers include demo:Diagram.
assert(~isfile(file) && ~isfolder(file) && isequal(size(initial),[2 6]) && ...
    isequal(size(last),[1 6]) && isscalar(erc) && erc>=0,'demo:Diagram','Invalid drawing request.');
fig = figure('Visible','off','Color',[246 249 251]/255,'MenuBar','none', ...
    'Units','pixels','Position',[10 10 1600 900],'InvertHardcopy','off','ToolBar','none', ...
    'PaperUnits','inches','PaperSize',[16 9],'PaperPosition',[0 0 16 9]);
done = onCleanup(@() close(fig));
navy = [15 39 59]/255;
gray = [79 105 125]/255;
cyan = [23 154 152]/255;
gold = [238 147 49]/255;
p = rap.config();
xy = p.palletSizeMm;
a = axes(fig,'Position',[0 0 1 1],'Visible','off','NextPlot','add','XLim',[0 1600],'YLim',[0 900]);
patch(a,[0 1600 1600 0],[739 739 900 900],navy,'EdgeColor','none');
caption(a,66,855,'MIXED PALLET     /     SYNTHETIC EXAMPLE',14,[111 224 209]/255);
caption(a,64,793,'Retrieve the lower carton',34,[1 1 1]);
caption(a,1138,849,'EXPECTED REHANDLES',13,[184 207 221]/255);
caption(a,1134,792,sprintf('%.5f moves',erc),28,[1 1 1]);
line(a,[800 800],[184 685],'Color',[205 219 226]/255);
line(a,[64 1535],[152 152],'Color',[205 219 226]/255);
caption(a,70,667,'01     Before the request',21,navy);
caption(a,70,619,'Carton 02 blocks the vertical lift of 01.',15,gray);
caption(a,866,667,'02     After recovery',21,navy);
caption(a,866,619,'Carton 02 now rests on the deck.',15,gray);
for j = 1:2
    ax = axes(fig,'Units','pixels','Position',[45+780*(j-1) 214 720 410], ...
        'NextPlot','add','Visible','off','DataAspectRatio',[1 1 1], ...
        'XLim',[0 xy(1)],'YLim',[0 xy(2)],'ZLim',[-110 490], ...
        'Projection','orthographic','SortMethod','depth');
    view(ax,-132,26);
    for x = [0 (xy(1)-95)/2 xy(1)-95]
        body(ax,[x 0 -100 95 xy(2) 75],[117 146 162]/255);
    end
    body(ax,[0 0 -25 xy 25],[174 195 205]/255);
    if j==1
        body(ax,initial(1,:),gold);
        body(ax,initial(2,:),cyan);
    else
        body(ax,last,cyan);
    end
end
patch(a,[70 94 94 70],[85 85 109 109],gold,'EdgeColor','none');
caption(a,112,97,'01   Recalled',15,navy);
patch(a,[382 406 406 382],[85 85 109 109],cyan,'EdgeColor','none');
caption(a,424,97,'02   Retained',15,navy);
caption(a,866,97,sprintf('Same %.0f x %.0f mm pallet',xy),15,navy);
caption(a,70,46,'Place 02 in the buffer, remove 01, then return 02 to the pallet.',14,gray);
print(fig,char(file),'-dpng','-r100');
end

function body(ax,r,color)
v = r(1:3)+r(4:6).*[0 0 0;1 0 0;1 1 0;0 1 0;0 0 1;1 0 1;1 1 1;0 1 1];
faces = [1 2 3 4;1 2 6 5;2 3 7 6;3 4 8 7;4 1 5 8;5 6 7 8];
colors = [0.61;0.80;0.84;0.84;0.67;1]*color;
patch(ax,'Vertices',v,'Faces',faces,'FaceVertexCData',colors,'FaceColor','flat', ...
    'EdgeColor',[246 249 251]/255,'LineWidth',1.05);
end

function caption(ax,x,y,txt,pt,color)
text(ax,x,y,txt,'FontName','Arial','FontSize',pt,'FontWeight','bold', ...
    'VerticalAlignment','middle','Color',color,'Interpreter','none');
end
