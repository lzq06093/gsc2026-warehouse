function shapes = supplyShapes(rows,boxes)
%SUPPLYSHAPES Fixed physical geometry in current placement order.
subset = boxes(rows(:,1));
dims = [[subset.lengthMm].' [subset.widthMm].' [subset.heightMm].'];
swap = rows(:,5)==90;
dims(swap,1:2) = dims(swap,[2 1]);
shapes = [rows(:,2:4) dims];
end
