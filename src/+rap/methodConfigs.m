function configs = methodConfigs()
%METHODCONFIGS Fixed section 6 catalog. Retain both named pairs of equal settings.
blank = struct('configId',"B0",'method',"B0",'theta',0,'lambdaMm',0,'muMm',0);
configs = repmat(blank,1,33);
names = ["B1" "B2" "M1" "M1R"];
theta = [(1:8)/8; zeros(2,8); 0 0 0.5 0.5 0.5 1 1 1];
lambda = [zeros(2,8); 100 200 350 500 750 1000 1500 2000; ...
    500 2000 500 1000 2000 500 1000 2000];
mu = [zeros(1,8); 10 25 50 75 100 150 200 400; zeros(2,8)];
for group = 1:numel(names)
    for j = 1:8
        configs(1+8*(group-1)+j) = struct('configId',names(group)+"-"+string(j), ...
            'method',names(group),'theta',theta(group,j), ...
            'lambdaMm',lambda(group,j),'muMm',mu(group,j));
    end
end
end
