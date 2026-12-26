function [order,more] = splitPallet(boxes,placed,rest)
%SPLITPALLET Preserve the fixed prefix and put displaced boxes on successive decks.
% Indices in the five-column rows refer to boxes, including any omitted IDs.
c = rap.config();
if isnumeric(boxes)
    sizes = boxes(:,1:3);
    weights = boxes(:,4);
else
    sizes = [[boxes.lengthMm].' [boxes.widthMm].' [boxes.heightMm].'];
    weights = [boxes.weightKg].';
end
order = zeros(0,5);
retry = [];
stock = zeros(0,6);
polygons = cell(0,1);
mass = 0;
more = cell(1,0);
for row = placed.'
    assert(retain(row.'),'rap:Refit','Invalid fixed prefix.');
end
for row = rest.'
    if retain(row.')
        order(end+1,:) = row.';
    else
        retry(end+1) = row(1);
    end
end
while ~isempty(retry)
    next = [];
    for i = retry
        list = rap.openSpots(stock,sizes(i,:),rotations(i),mass,weights(i));
        if isempty(list)
            next(end+1) = i;
            continue
        end
        item = [i list(1,[1:3 7])];
        assert(retain(item),'rap:Refit','Inconsistent stable candidate.');
        if isempty(more)
            order(end+1,:) = item;
        else
            more{end}(end+1,:) = item;
        end
    end
    if isempty(next)
        break
    end
    assert(isempty(more) || ~isempty(more{end}),'rap:Refit','Box cannot fit alone.');
    stock = zeros(0,6);
    polygons = cell(0,1);
    mass = 0;
    more{end+1} = zeros(0,5);
    retry = next;
end

    function angles = rotations(i)
        angles = c.horizontalRotationsDeg;
        if isstruct(boxes)
            angles = boxes(i).allowedRotationsDeg;
        end
    end

    function valid = retain(item)
        valid = false;
        index = item(1);
        dims = sizes(index,:);
        if item(5)==90
            dims(1:2) = dims([2 1]);
        end
        lo = item(2:3);
        hi = lo+dims(1:2);
        over = min(hi,stock(:,1:2)+stock(:,4:5))-max(lo,stock(:,1:2));
        covered = all(over>0,2);
        top = max([0;stock(covered,3)+stock(covered,6)]);
        if ~ismember(item(5),rotations(index)) || any(lo<0) || any(hi>c.palletSizeMm) || ...
                item(4)~=top || top+dims(3)>c.maxHeightMm || mass+weights(index)>c.maxWeightKg
            return
        end
        pose = [item(2:4) dims];
        [poly,~,valid] = rap.supportPolygon(stock,polygons,pose);
        if valid
            stock(end+1,:) = pose;
            polygons{end+1,1} = poly;
            mass = mass+weights(index);
        end
    end
end
