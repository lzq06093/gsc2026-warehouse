function o = gate4Order(values,serial)
%GATE4ORDER Build a synthetic parcel set with the production risk allocator.
values = reshape(values,[],4);
n = size(values,1);
x = struct('orderId',"example",'destination',"Test",'boxCount',n,'firstBox',1, ...
    'articles',"Test",'articleIndex',ones(n,1),'dimensionsMm',values(:,1:3),'weightKg',values(:,4));
o = rap.makeOrder(x,"example",serial,0.03);
end
