function z = executionProgram(G,scenario,slow)
%EXECUTIONPROGRAM Numeric controller table shared by the two execution hosts.
p = G.timing;
m = rap.warehouseMap("islands");
assert(isscalar(slow) && islogical(slow) && isscalar(scenario) && scenario==fix(scenario) && ...
    scenario>0,'rap:ExecutionInput','Scenario number and logical perturbation required.');
a = G.rows;
count = size(a,1);
links = G.edges(:,1:2);
links = unique(links(a(links(:,1),1)~=a(links(:,2),1),:),'rows');
width = max([1;accumarray(links(:,2),1,[count 1])]);
% Numeric fields are actor, class, earliest launch, duration or deadline,
% target centre, heading and the completed IDs needed from the other actors.
M = zeros(count,7+width);
M(:,1:3) = [a(:,1:2) a(:,3)*p.period];
M(:,4) = (a(:,4)-a(:,3))*p.period;
deadline = ismember(a(:,2),[3 16]);
M(deadline,4) = a(deadline,4)*p.period;
M(a(:,2)==16,3) = M(a(:,2)==16,3)-1;
M(:,5:7) = [(a(:,5:6)-.5)*p.cellM a(:,7)];
cursor = 7*ones(count,1);
for k = 1:size(links,1)
    b = links(k,2);
    cursor(b) = cursor(b)+1;
    M(b,cursor(b)) = links(k,1);
end
xy = (m.robots-.5)*p.cellM;
seed = p.seed+scenario;
draw = rap.seededUniform(2*p.robots,seed);
theta = 2*pi*draw(2:2:end);
bias = (p.errorM*draw(1:2:end)).*[cos(theta) sin(theta)];
% Rows share timing constants but own separate biases and disturbance clocks.
q = repmat([0 0 0 0 1 round(1000*p.speed) round(1000*p.accel*p.stepS) ...
    p.period p.settleSamples 1-exp(-p.stepS/p.lagS) round(p.quarterS*p.period) ...
    round(1000*p.speed*p.slowFactor) p.cellM],p.agents,1);
q(:,1) = G.last;
q(1:p.robots,2:3) = bias;
if slow
    q(p.slowRobot,4) = p.slowS*p.period;
    q(p.robots+p.slowArm,5) = p.armDurationFactor;
end
% State holds the completed ID, active grant, launch, duration, class, pose,
% reference endpoints, yaw endpoints, profile areas, first motion and tick.
S = zeros(p.agents,18);
S(:,1) = [0;G.last(1:end-1)];
S(:,17) = -1;
S(1:p.robots,6:7) = xy+bias;
S(1:p.robots,9:10) = xy;
S(1:p.robots,11:12) = xy;
z = struct('book',M,'parameters',q,'initial',S,'seed',seed,'slow',slow,'timing',p, ...
    'maxTick',p.period*max(300,ceil(3*during(G))));
end

function seconds = during(G)
seconds = max(G.rows(:,4));
end
