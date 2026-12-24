function sequence = boxOrder(order, theta)
%BOXORDER Stable postponement of the first high-risk boxes in footprint order.
issues = rap.validateOrder(order);
if ~isempty(issues)
    error('rap:InvalidOrder','%s',strjoin(issues,newline));
end
if ~isnumeric(theta) || ~isreal(theta) || ~isscalar(theta) || ...
        ~isfinite(theta) || theta < 0 || theta > 1
    error('rap:PostponeShare','Expected a finite scalar share in [0,1].');
end
boxes = order.boxes;
% Give each ID its own lexical rank before sorting the two numeric keys.
[~,byId] = sort([boxes.boxId]);
idRank = zeros(numel(boxes),1);
idRank(byId) = 1:numel(boxes);
area = [boxes.lengthMm].*[boxes.widthMm];
[~,base] = sortrows([-area(:) -[boxes.heightMm].' idRank]);
sequence = base.';
high = [boxes(sequence).isHighRisk];
k = nnz(high);
if theta > 0 && k > 0
    count = max(1,floor(double(theta)*k+0.5));
    move = high & cumsum(high) <= count;
    sequence = [sequence(~move) sequence(move)];
end
end
