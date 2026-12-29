function [v,units,labels,m,example] = figureControls()
%FIGURECONTROLS Floor service points and an exact three-carton example.
%   Inputs - No arguments.
%   Outputs - Service coordinates, units, keys, layout and control deck.
%   Units - cells, mm and expected moves.
%   Errors - Local identifiers include rap:FigureInput.
m = rap.expressMap(rap.heavyMap(rap.warehouseMap("islands")));
wide = rap.oversizeMap();
n = size(m.inbound,1);
k = size(m.islands,1);
bots = size(m.robots,1);
labels = ["intake" "rack" "outbound" "home" "direction" "carrier" "oversize"];
doors = [ones(n,1) m.inbound (1:n).'==m.bigDoor zeros(n,1)];
racks = [2*ones(k,1) m.islands+1.5 (1:k).'==m.strongIsland zeros(k,1)];
arm = zeros(m.armCount,5);
for j = 1:m.armCount
    arm(j,:) = [3 mean(m.lanes(m.feeds(j,:),:),1) j==m.bigLane 0];
end
homes = [4*ones(bots,1) m.robots zeros(bots,2)];
signs = zeros(m.width,5);
used = 0;
mid = (m.inbound(1,2)+m.exit(2))/2;
for x = 1:m.width
    a = m.index(floor(mid),x);
    b = m.index(ceil(mid),x);
    if a>0 && b>0 && (m.distance(a,b)==1)~=(m.distance(b,a)==1)
        used = used+1;
        signs(used,:) = [5 x mid 0 2*(m.distance(a,b)==1)-1];
    end
end
signs = signs(1:used,:);
cart = [6 m.express.dock+mean(m.express.offset,1) 0 0;6 m.express.out+mean(m.express.offset,1) 0 0];
side = [7*ones(numel(wide.places),1) [repmat(wide.xMm,numel(wide.places),1) wide.centerMm.']/m.cellMm+.5 ...
    zeros(numel(wide.places),2)];
v = [doors;racks;arm;homes;signs;cart;side];
v = [(1:size(v,1)).' v];
units = ["U"+string(1:n) "K"+string(1:k) "A"+string(1:m.armCount) "R"+string(1:bots) ...
    "L"+string(1:size(signs,1)) m.express.id m.express.id+"-out" wide.places];
assert(numel(units)==size(v,1),'rap:FigureInput','Floor identity.');
d = logical(triu(ones(3),1));
risk = [.10;.20;.05];
[~,charge] = rap.erc(d,risk);
example = [(1:3).' risk sum(d,2) charge d.'*risk];
end
