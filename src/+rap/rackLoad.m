function result = rackLoad(box)
%RACKLOAD Side-grip margins in N, Nm and kg, after the intake screen.
names = {'lengthMm','widthMm','heightMm','weightKg'};
if nargin~=1 || ~isstruct(box) || ~isscalar(box) || ~all(isfield(box,names))
    error('rap:RackInput','Expected one box with dimensions and weight.');
end
for j = 1:numel(names)
    x = box.(names{j});
    if ~isa(x,'double') || ~isreal(x) || ~isscalar(x) || ~isfinite(x) || x<=0
        error('rap:RackInput','Expected positive finite dimensions and weight.');
    end
end
s = rap.rackStation();
L = max(box.lengthMm,box.widthMm);
B = min(box.lengthMm,box.widthMm);
h = box.heightMm;
w = box.weightKg;
E = min(s.tool(2,3),h-20);
F = s.pressure*min(s.tool(2,2),B-20)*E;
a = 9.81+s.maxAccel;
m = w+s.toolKg;
z = (w*(200+L/2)+100*s.toolKg)/m;
margin = [s.friction*F-s.factor*w*a ...
    (F*E/2-s.factor*w*(a*L/2+s.maxAccel*h/2))/1000 ...
    0.95*min(s.arm.payloadKg,24-z/50)-m];
result = struct('marginNNmKg',margin,'islandEightOnly',h<s.height(1) || any(margin < -1e-6));
end
