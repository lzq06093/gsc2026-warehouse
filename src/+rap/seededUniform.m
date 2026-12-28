function draws = seededUniform(n,seed)
%SEEDEDUNIFORM The word stream used by seededOrder, after the same warm-up.
validateattributes(n,{'numeric'},{'real','scalar','finite','integer','>=',0,'<=',10000000});
validateattributes(seed,{'numeric'},{'real','scalar','finite','integer','>=',1,'<=',4294944442});
n = double(n);
draws = zeros(n,1);
p = double(seed);
q = p;
x = p;
y = p;
a = p;
b = p;
first = 4294967087;
second = 4294944443;
for k = -999:n
    t = mod(1403580*y-810728*x,first);
    u = mod(527612*q-1370589*a,second);
    x = y;
    y = p;
    p = t;
    a = b;
    b = q;
    q = u;
    if k>0
        draws(k) = mod(t-u,first)/(first+1);
    end
end
end
