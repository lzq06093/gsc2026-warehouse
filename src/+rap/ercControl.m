function row = ercControl(k)
%ERCCONTROL Deterministic small stacks with slight offsets and up to four columns.
n = 1+mod(k-1,12);
lanes = 1+mod(floor((k-1)/12),4);
i = (0:n-1).';
level = floor(i/lanes);
xyz = [250*mod(i,lanes)+2*level zeros(n,1) 100*level];
D = rap.blockers([xyz repmat([220 180 100],n,1)]);
rates = [1 3 5 10];
p = rap.assignRecall(n,rates(1+mod(floor((k-1)/48),4))/100,105000+k);
value = rap.erc(D,p);
full = rap.enumerateErc(D,p);
assert(abs(value-full)<=1e-12,'rap:PilotErc','Synthetic recall mismatch.');
row = [k n 2^n value full];
end
