function v = vehicleStep(c)
%VEHICLESTEP One sampled vehicle. Column 8 is unwrapped yaw in quarter turns.
v = c(1:18);
now = v(18);
v(18) = now+1;
if c(32)>0
    v(2:5) = [c(32) now c(34) c(33)];
    v(11:14) = [c(35:36) v(8) c(37)];
    if v(5)==1
        if v(17)<0
            v(17) = now;
        end
        limit = max(0,v(17)+c(22)-now);
        distance = sum(abs(v(11:12)-v(9:10)));
        [span,norm] = rap.vehicleProfile(distance,c(24),c(25),c(30),limit,c(26));
        v(4) = span+c(27);
        v(15:16) = [norm 0];
    end
end
demand = v(9:10);
if v(2)>0
    age = v(18)-v(3);
    if v(5)==1
        t = v(4)-c(27);
        if age<=t
            speed = min(c(24),c(25)*min(age,t-age));
            left = v(17)+c(22)-v(3);
            if left>0
                speed = min(speed,c(30)+c(25)*max(0,age-left));
            end
            v(16) = v(16)+speed;
            fraction = (v(16)-.5*speed)/v(15);
            demand = v(9:10)+fraction*(v(11:12)-v(9:10));
        else
            demand = v(11:12);
        end
    elseif v(5)==2
        v(8) = v(13)+(v(14)-v(13))*age/v(4);
    end
    if age==v(4)
        v(1) = v(2);
        v(2) = 0;
        v(9:10) = v(11:12);
    end
end
v(6:7) = v(6:7)+c(28)*(demand+c(20:21)-v(6:7));
end
