function auditBudget(b)
%AUDITBUDGET Reconstruct choices, volume and the frontier from the 68 observations.
require(isequal(size(b.raw),[68 4]) && isequal(size(b.selection),[80 11]) && ...
    all(isfinite(b.raw),'all') && all(b.raw(:,4)>=0));
require(all(b.fill(:,4)>0 & b.fill(:,4)<=1) && all(isfinite(b.fill),'all'));
base = b.raw(1,3);
require(isequal(b.stratum,1+(b.density>0.42781458333333333)+(b.density>0.4507847222222222)));
front = zeros(0,5);
filled = 0;
selected = 0;
for pct = [1 3 5 10]
    table = b.raw(b.raw(:,1)==pct,:);
    require(isequal(table(:,2),(1:17).') && table(1,3)==base);
    for col = 1:17
        rows = b.fill(b.fill(:,1)==pct & b.fill(:,2)==col,:);
        require(isequal(rows(:,3),(1:table(col,3)).') && abs(sum(rows(:,4))-b.density*base)<1e-12);
        filled = filled+size(rows,1);
    end
    for g = 1:4
        cap = [base base+1 base-1 b.selection(selected+1,8)];
        bound = cap(g);
        require(isfinite(bound) && bound>=0 && fix(bound)==bound && (g~=4 || bound>=max(table(:,3))));
        simple = 0;
        for family = 1:5
            limit = bound;
            if g<4 && family>3
                limit = simple;
            end
            subset = table(options(family),:);
            eligible = subset(subset(:,3)<=limit,:);
            over = isempty(eligible);
            if over
                eligible = subset(subset(:,3)==min(subset(:,3)),:);
            end
            ties = eligible(eligible(:,4)<=min(eligible(:,4))+1e-9,:);
            winner = sortrows(ties,[3 2]);
            a = winner(1,:);
            if family==2
                simple = a(3);
            end
            expected = [pct g family a(2:4) double(family>1 && a(2)==1) bound limit double(a(3)>bound) double(over)];
            selected = selected+1;
            require(isequal(b.selection(selected,:),expected));
        end
    end
    for family = 1:5
        subset = table(options(family),:);
        for number = reshape(unique(subset(:,3)),1,[])
            choices = subset(subset(:,3)==number,:);
            best = min(choices(:,4));
            id = min(choices(choices(:,4)-best<=1e-12,2));
            front(end+1,:) = [pct family number best id];
        end
    end
end
require(isequal(b.front,front) && size(b.fill,1)==filled);
end

function ids = options(family)
ids = 1;
if family>1
    ids = [ids (family-2)*4+(2:5)];
end
end

function require(ok)
assert(ok,'rap:PilotBudget','Selection, capacity or fill evidence is inconsistent.');
end
