function [updated,target,valve,signal,halt] = cellControl(data,state,q,v,sensor,stop)
%CELLCONTROL One synchronous transition. No persistent or implicit state.
p = rap.cellTiming();
h = p.stepS;
state = reshape(state,1,6);
q = reshape(q,1,6);
v = reshape(v,1,6);
id = state(1);
tau = state(2);
phase = state(3);
count = state(4);
rate = state(5);
vac = state(6);
row = data(id,:);
ok = sensor(1);
halt = phase >= 5;
rate = min(1,max(0,rate+max(-h/p.brakeS,min(h/p.brakeS,(1-stop)-rate))));
next = tau;
if phase == 1
    next = min(tau+h*rate,row(15));
end
ref = rap.cellReference(row,tau);
target = [ref rap.cellReference(row,next)].';
advance = false;
switch phase
    case 1
        tau = next;
        if tau >= row(15)
            phase = 2;
        end
    case 2
        if max(abs(row(7:12)-q)) <= p.settleDeg && max(abs(v)) <= p.settleSpeed && rate == 1
            if row(16) == 0
                advance = true;
            else
                phase = row(16)+2;
                vac = double(row(16) == 1);
                count = 0;
            end
        end
    case 3
        count = count+1;
        if ok == 1 && rate == 1
            advance = true;
        elseif count >= round(p.gripLimitS/h) && ok == 0
            phase = 6;
        end
    case 4
        count = count+1;
        advance = ok == 0 && rate == 1;
end
valve = [vac;id];
if advance
    if row(17) == 1
        phase = 5;
    else
        id = id+1;
        tau = 0;
        phase = 1;
    end
end
updated = [id;tau;phase;count;rate;vac];
signal = [state(1) state(3) rate ref q v ok vac].';
end
