function frames = demoAisle(side,seconds)
%DEMOAISLE Reconstruct custody for the walkthrough from finished transfers.
%   Inputs - Checked oversize history and increasing integer times.
%   Outputs - Occupancy, current carrier load, center and open requests.
%   Units - mm and model seconds.
%   Errors - Local identifiers include demo:Custody.
assert(isa(seconds,'double') && isreal(seconds) && isrow(seconds) && ~isempty(seconds) && ...
    all(isfinite(seconds) & seconds>=0 & seconds==fix(seconds)) && all(diff(seconds)>0), ...
    'demo:Custody','Expected increasing nonnegative sample seconds.');
frames = rap.oversizeScene(side,seconds);
m = side.map;
holder = zeros(1,numel(side.items));
asked = false(size(holder));
cursor = 1;
for i = 1:numel(seconds)
    while cursor<=size(side.log,1) && side.log(cursor,1)<=seconds(i)
        e = side.log(cursor,:);
        cursor = cursor+1;
        item = e(3);
        switch m.events(e(2))
            case "Request"
                asked(item) = true;
            case {"Admit","Reject","Load","Depart"}
                assert(holder(item)==e(4),'demo:Custody','Unmatched transfer source.');
                holder(item) = e(5);
            case "Pick"
                assert(holder(item)==e(4) && ~any(holder==m.cart),'demo:Custody','Pickup ownership.');
                holder(item) = m.cart;
            case "Drop"
                assert(holder(item)==m.cart && e(4)==m.cart,'demo:Custody','Drop without cargo.');
                holder(item) = e(5);
        end
    end
    frames(i).counts = arrayfun(@(k) nnz(holder==k),1:numel(m.places));
    frames(i).load = nnz(holder==m.cart);
    frames(i).asks = nnz(asked & holder~=m.ret & holder~=m.human);
end
end
