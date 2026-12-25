function arm = armModel(name)
%ARMMODEL Nominal UR standard DH chains and the project capsule approximation.
if nargin ~= 1 || ~isstring(name) || ~isscalar(name) || ismissing(name)
    error('rap:ArmInput','Expected a scalar arm name.');
end
persistent large reference
switch name
    case "UR20"
        if isempty(large)
            large = build(name,[236.3 0 0 201 159.3 154.3],[0 -862 -728.7 0 0 0], ...
                20,260,43,[125 125 100 100 80 65 65 65]);
        end
        arm = large;
    case "UR10e"
        if isempty(reference)
            reference = build(name,[180.7 0 0 174.15 119.85 116.55],[0 -612.7 -571.55 0 0 0], ...
                12.5,176.2,39.3,[95 95 75 75 60 50 50 50]);
        end
        arm = reference;
    otherwise
        error('rap:ArmInput','Unknown arm name.');
end
end

function arm = build(name,d,a,payload,s,e,radii)
labels = ["base" "shoulder" "upperArm" "elbow" "forearm" "wrist1" "wrist2" "wrist3"];
frames = [0 1 2 2 3 3 4 5];
start = [0 0 0;0 0 0;-a(2) 0 s;0 0 s;-a(3) 0 e;0 0 e;0 0 0;0 0 0];
stop = [0 0 d(1);0 0 s;0 0 s;0 0 e;0 0 e;0 0 d(4);0 0 d(5);0 0 d(6)];
for i = 1:8
    parts(i) = struct('name',labels(i),'frame',frames(i),'aMm',start(i,:), ...
        'bMm',stop(i,:),'radiusMm',radii(i));
end
limits = repmat([-360 360],6,1);
limits(3,:) = [-180 180];
arm = struct('name',name,'dMm',d,'aMm',a,'alphaDeg',[90 0 0 90 -90 0], ...
    'limitsDeg',limits,'payloadKg',payload,'capsules',parts);
end
