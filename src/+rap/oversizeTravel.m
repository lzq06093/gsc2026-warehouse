function positions = oversizeTravel(legs,endS,map)
%OVERSIZETRAVEL Sample dock coordinate and physical center at each second.
positions = [(0:endS).' repmat([map.xMm map.yMm(map.in) map.centerMm(map.in)],endS+1,1)];
for k = 1:size(legs,1)
    edge = legs(k,:);
    elapsed = (0:edge(2)-edge(1)).';
    a = edge(9);
    T = edge(10);
    if edge(8)==1
        progress = (min(elapsed,a).^2/2+a*max(0,elapsed-a)-max(0,elapsed-T+a).^2/2)/(a*(T-a));
    else
        progress = 1-(max(0,a-elapsed)/a).^2;
    end
    points = edge(3:4)+progress.*(edge(5:6)-edge(3:4));
    positions(edge(1)+1:edge(2)+1,3:4) = points;
    until = endS;
    if k<size(legs,1)
        until = legs(k+1,1);
    end
    positions(edge(2)+2:until+1,3:4) = repmat(points(end,:),until-edge(2),1);
end
end
