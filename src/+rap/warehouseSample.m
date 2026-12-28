function row = warehouseSample(state,n)
%WAREHOUSESAMPLE Keep every live field except the common clock, logged separately.
row = [reshape(state(:,1:5),1,[]) reshape(state(1:n,6:17).',1,[])];
end
