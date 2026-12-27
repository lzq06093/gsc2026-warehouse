function rows = supplyText(bargains)
%SUPPLYTEXT Comparable integer receipts. Keep wall clocks separate.
rows = strings(1,numel(bargains));
for k = 1:numel(bargains)
    x = bargains(k);
    fields = [string([x.timeS x.lane]) x.palletId join(x.window,",") ...
        string([x.rounds x.asked x.originalJ x.chosenJ]) join(string(x.chosen),"")];
    for offer = x.offers.'
        fields(end+1) = join(string(offer.'),",");
    end
    rows(k) = join(fields,"|");
end
end
