function y = demoTravel(legs,home,t)
%DEMOTRAVEL Continuous carrier center between the recorded side-aisle samples.
%   Inputs - Motion rows, starting center and sample times.
%   Outputs - Continuous longitudinal position through motion and braking.
%   Units - mm and model seconds.
%   Errors - Local identifiers include demo:Track.
assert(isa(legs,'double') && isreal(legs) && ismatrix(legs) && size(legs,2)==10 && all(isfinite(legs),'all') && ...
    isa(home,'double') && isreal(home) && isscalar(home) && isfinite(home) && ...
    isa(t,'double') && isreal(t) && isrow(t) && all(isfinite(t) & t>=0), ...
    'demo:Track','Invalid travel coordinates.');
y = repmat(home,size(t));
last = home;
endS = 0;
for i = 1:size(legs,1)
    p = legs(i,:);
    ramp = p(9);
    span = p(10);
    duration = p(2)-p(1);
    assert(p(1)>=endS && duration>0 && duration<=span && abs(p(4)-last)<1e-7 && ramp>0 && ramp<=span && ...
        ismember(p(8),[1 2]),'demo:Track','Motion legs must join continuously.');
    u = min(duration,max(0,[t-p(1) duration]));
    if p(8)==1
        assert(2*ramp<=span+1e-10,'demo:Track','Invalid acceleration interval.');
        half = min(u,span-u);
        progress = (half.^2-max(0,half-ramp).^2)/(2*ramp*(span-ramp));
        after = u>span/2;
        progress(after) = 1-progress(after);
    else
        progress = 1-(1-min(1,u/ramp)).^2;
    end
    position = p(4)+progress*(p(6)-p(4));
    last = position(end);
    position = position(1:end-1);
    y(t>=p(1)) = position(t>=p(1));
    endS = p(2);
end
end
