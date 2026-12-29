function c = orbitClock(index)
%ORBITCLOCK Exact presentation clock for the synthetic warehouse film.
% Inputs - Zero-based movie frame, a scalar integer from 0 through 1079.
% Outputs - Seconds, floor sample, fractional step and camera orientation.
% Units - Seconds, frames and degrees.
% Errors - film:OrbitFrame rejects missing, fractional or out-of-range frames.
if nargin~=1 || ~isa(index,'double') || ~isreal(index) || ~isscalar(index) || ...
        ~isfinite(index) || index<0 || index>=1080 || index~=fix(index)
    error('film:OrbitFrame','Expected one frame in the synthetic film.');
end
step = min(840,max(0,index-150));
ramp = 60;
x = min(step,840-step);
area = min(x,ramp)*(x-min(x,ramp)/2)/ramp;
if step>420
    area = 780-area;
end
angle = -65+360*area/780;
c = struct('index',index,'fps',30,'frames',1080,'timeS',390+index/5, ...
    'tick',390+floor(index/5),'fraction',mod(index,5)/5,'azimuth',angle, ...
    'elevation',24+11*sind(angle)^2,'orbit',step>0 && step<840);
end
