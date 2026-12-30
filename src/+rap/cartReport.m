function info = cartReport(W)
%CARTREPORT Keep evidence sparse by recording only the start of each step.
tr = W.cartTrace;
claims = strings(1,size(tr.claims,1));
for i = 1:numel(claims)
    claims(i) = string(tr.claims(i,1))+"|"+W.orders(tr.claims(i,2)).orderId;
end
cycles = strings(1,size(tr.cycles,1));
for i = 1:numel(cycles)
    x = tr.cycles(i,:);
    cycles(i) = string(x(1))+"|"+W.pallets(x(2)).palletId+"|"+string(x(3));
end
moves = strings(1,size(tr.moves,1));
for i = 1:numel(moves)
    moves(i) = join(string(tr.moves(i,1:3)),"|");
end
n = nnz(W.cart.collected);
attempts = n+sum(W.cart.scans);
if isfield(W,'edit')
    attempts = attempts+W.edit.aborted;
end
info = struct('claims',claims,'cycles',cycles,'moves',moves,'retries',tr.retries, ...
    'forced',numel(tr.forced),'collected',n,'scanS',W.map.time.scanS*(attempts+sum([W.doorStats.unloaded])));
end
