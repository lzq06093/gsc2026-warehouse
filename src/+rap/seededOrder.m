function order = seededOrder(n, seed)
%SEEDEDORDER One-based Fisher-Yates permutation with a 1000-step warm-up.
validateattributes(n,{'numeric'},{'real','scalar','finite','integer','>=',1,'<=',1000000});
validateattributes(seed,{'numeric'},{'real','scalar','finite','integer','>=',1,'<=',4294944442});
n = double(n);
m1 = 4294967087;
m2 = 4294944443;
a1 = double(seed);
a2 = a1;
a3 = a1;
b1 = a1;
b2 = a1;
b3 = a1;
order = 1:n;
% Reduce products separately to keep intermediate integers exact.
for k = n+1000:-1:2
    p = mod(mod(1403580*a2,m1) - mod(810728*a1,m1),m1);
    q = mod(mod(527612*b3,m2) - mod(1370589*b1,m2),m2);
    a1 = a2;
    a2 = a3;
    a3 = p;
    b1 = b2;
    b2 = b3;
    b3 = q;
    if k <= n
        z = mod(p-q,m1);
        j = floor(k*z/4294967088)+1;
        order([k j]) = order([j k]);
    end
end
end
