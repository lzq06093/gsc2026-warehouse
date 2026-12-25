function sensor = cellVacuum(valve,previous,failRow)
%CELLVACUUM Delay the new command by consecutive grip or release samples.
p = rap.cellTiming();
ok = previous(1);
count = previous(2);
if valve(1) == ok || (valve(1) == 1 && valve(2) == failRow)
    count = 0;
else
    count = count+1;
    delay = p.releaseS;
    if valve(1) == 1
        delay = p.gripS;
    end
    if count >= round(delay/p.stepS)
        ok = valve(1);
        count = 0;
    end
end
sensor = [ok;count];
end
