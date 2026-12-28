function order = pilotBoxes(values,rank)
%PILOTBOXES Numeric aliases preserve order, dimensions, mass and product equality.
assert(isa(values,'double') && size(values,2)==5 && all(values>0 & isfinite(values),'all'));
assert(all(values(:,5)==floor(values(:,5))) && all(values(:,5)<=size(values,1)));
order = rap.gate4Order(values(:,1:4),rank);
for k = 1:numel(order.boxes)
    order.boxes(k).productId = "article-"+string(values(k,5));
end
end
