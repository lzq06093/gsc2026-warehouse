function s = cartScene(a,tr,t)
%CARTSCENE Interpolate a single two-second step for the overhead view.
s.id = a.id;
s.anchor = a.dock;
s.moving = false;
k = find(tr.moves(:,1)<=t,1,'last');
if ~isempty(k)
    if k>1
        s.anchor = tr.moves(k-1,2:3);
    end
    fraction = min(1,(t-tr.moves(k,1))/a.moveS);
    s.moving = fraction<1;
    s.anchor = s.anchor+fraction*(tr.moves(k,2:3)-s.anchor);
end
end
