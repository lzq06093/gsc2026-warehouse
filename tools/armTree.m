function tree = armTree(name)
%ARMTREE Independent toolbox representation. SI units and zero body masses.
arm = rap.armModel(name);
tree = rigidBodyTree('DataFormat','row');
% The tree root has no mass property. Use a fixed body for frame zero.
base = rigidBody("mount");
base.Mass = 0;
attach(base,arm.capsules(1));
addBody(tree,base,tree.BaseName);
parent = base.Name;
for k = 1:6
    body = rigidBody("dh"+k);
    body.Mass = 0;
    joint = rigidBodyJoint("axis"+k,"revolute");
    joint.PositionLimits = deg2rad(arm.limitsDeg(k,:));
    setFixedTransform(joint,[arm.aMm(k)/1000 deg2rad(arm.alphaDeg(k)) arm.dMm(k)/1000 0],"dh");
    body.Joint = joint;
    for cap = arm.capsules([arm.capsules.frame] == k)
        attach(body,cap);
    end
    addBody(tree,body,parent);
    parent = body.Name;
end
end

function attach(body,cap)
a = cap.aMm/1000;
b = cap.bMm/1000;
r = cap.radiusMm/1000;
z = (b-a)/norm(b-a);
y = [0 1 0];
pose = eye(4);
pose(1:3,1:3) = [cross(y,z);y;z].';
pose(1:3,4) = (a+b).'/2;
addVisual(body,"Cylinder",[r norm(b-a)],pose);
addVisual(body,"Sphere",r,trvec2tform(a));
addVisual(body,"Sphere",r,trvec2tform(b));
end
