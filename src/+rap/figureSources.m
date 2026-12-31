function D = figureSources(folder,mode)
%FIGURESOURCES Process published measurements only, after locking the analysis mode.
%   Inputs - Result folder and locked analysis mode.
%   Outputs - Named tables and source metadata for plotting.
%   Units - per-series units.
%   Errors - Local identifiers include rap:FigureInput.
if nargin<2
    mode = "pilot";
end
mode = string(mode);
p = rap.analysisPlan(mode);
folder = string(folder);
assert(isscalar(folder) && isfolder(folder),'rap:FigureInput','Expected the published result folder.');
D.mode = mode;
D.plan = p;
D.names = ["01_floor" "02_erc" "03_e1_sampling" "04_e2_tradeoff" "05_e2_differences" ...
    "06_e3_supply" "07_e4_repair" "08_e5_stress" "09_e8_recall" "10_e6_discovery" ...
    "11_e7_timing" "12_gates"];
D.rates = [1 3 5 10];
D.methods = ["B0" "B1" "B2" "M1" "M1R" "M1RB" "B1B2" "M1RB2"];
D.caps = ["minus1" "base" "plus1" "free"];
D.policies = ["fixed" "oneway" "twoway"];
D.tiers = ["lower" "middle" "upper"];
D.repairs = ["rebuild" "rebuildFree" "restore" "local"];
D.stress = ["risk" "robot" "rack" "urgent" "closure" "energy" "burst"];
D.locations = ["expected" "inbound" "rack" "robot" "feed" "deck" "sealed"];
D.panels = ["random" "rule" "ai"];
D.F = cell(1,numel(D.names));
D.keys = cell(size(D.F));
[D.F{1},names,kind,D.map,D.F{2}] = rap.figureControls();
D.keys{1} = {1,names;2,kind};
D.keys{2} = {1,["A" "B" "C"]};
[D.F{3},D.F{4},D.F{5},D.pairs,D.conditions] = palletPanels(folder,D);
D.keys{4} = {2,D.methods;3,D.caps};
[D.F{6},D.pairs] = supplyPanel(folder,D);
D.keys{6} = {5,["through" "stock"];6,D.policies};
t = tagged(folder,"e4_free",mode);
if mode=="pilot"
    for suffix = ["e4" "e4_ample"]
        old = tagged(folder,suffix,mode);
        for name = string(old.Properties.VariableNames)
            if name~="computeSeconds"
                need(isequaln(old.(name),t.(name)),"Changed historical repair fields");
            end
        end
    end
end
D.e4 = rap.repairPanel(t,p);
D.F{7} = D.e4.bars;
for key = D.e4.ids
    D.pairs.(key) = D.e4.pairs.(key);
end
D.keys{7} = {1,D.tiers;2,D.repairs;14,D.e4.labels;15,D.e4.labels};
[D.F{8},D.F{9}] = stressPanels(folder,D);
D.keys{8} = {1,D.stress};
D.keys{9} = {1,D.locations};
D.F{10} = discoveries(folder,D.panels);
D.keys{10} = {1,D.panels};
[D.F{11},schedules] = plantPanel(folder);
D.keys{11} = {1,schedules};
D.F{12} = decisions(folder);
D.keys{12} = {1,["G2_first" "G2_repeat" "G3" "G4_first" "G4_repeat"]};
end

function [samples,trade,points,summary,conditions] = palletPanels(folder,D)
conditions = zeros(numel(D.rates)*numel(D.caps)*7,15);
pallets = cell(numel(D.rates),1);
trade = zeros(numel(D.rates)*numel(D.methods)*numel(D.caps),7);
entryIndex = 0;
for rateIndex = 1:numel(D.rates)
    rate = D.rates(rateIndex);
    t = tagged(folder,compose("e1_%02d",rate),D.mode);
    series = cell(height(t),1);
    for i = 1:height(t)
        parts = split(t.perPallet(i),"|");
        records = zeros(numel(parts),23);
        for j = 1:numel(parts)
            v = fieldsOf(parts(j));
            need(numel(v)==23 && v(1)==j && v(2)==rate && abs(v(10)/100000-v(12))<1e-9 && ...
                abs(v(9)-v(8)+v(6))<1e-9,"Sample receipt");
            records(j,:) = v;
        end
        need(abs(sum(records(:,6))-number(t.independentErc(i)))<1e-8,"Pallet sum");
        series{i} = [repmat([rate i],size(records,1),1) records(:,[1 6 12 8 9])];
    end
    pallets{rateIndex} = rap.figureSamples(vertcat(series{:}));
    u = tagged(folder,compose("e2_all_%02d",rate),D.mode);
    n = height(u);
    need(n==height(t),"Pallet pairing");
    if D.mode=="pilot"
        earlier = tagged(folder,compose("e2_%02d",rate),D.mode);
        prior = tagged(folder,compose("e2_pool_%02d",rate),D.mode);
        for field = string(earlier.Properties.VariableNames)
            if field~="computeSeconds"
                need(isequaln(earlier.(field),prior.(field)),"Historical E2 fields");
            end
        end
        clocks = ["computeSeconds" "M1RSeconds" "M1RBSeconds" "firstTimed"];
        for field = string(prior.Properties.VariableNames)
            if ~ismember(field,clocks)
                need(isequaln(prior.(field),u.(field)),"Earlier seven E2 choices changed");
            end
        end
        need(all(number(prior.M1RSeconds)>0 & number(prior.M1RBSeconds)>0),"Historical timing");
        expected = ["M1R" "M1RB"];
        need(isequal(prior.firstTimed,reshape(expected(1+mod((1:n)+rateIndex,2)),[],1)),"Historical timing order");
        need(all(number(u.M1RSeconds)>0 & number(u.M1RBSeconds)>0 & number(u.M1RB2Seconds)>0),"Candidate timing");
        cycle = ["M1R" "M1RB" "M1RB2"];
        expected = cycle(1+mod((1:n).'+rateIndex-2+(0:2),3));
        need(isequal([u.firstTimed u.secondTimed u.thirdTimed],expected),"Three-clock rotation");
    end
    roster = [D.methods "B1B2M1"];
    cells = zeros(n,8,numel(roster),numel(D.caps));
    for j = 1:numel(roster)
        for k = 1:numel(D.caps)
            field = roster(j)+"_"+D.caps(k);
            data = zeros(n,8);
            for i = 1:n
                entry = fieldsOf(u.(field)(i));
                need(entry(2)>=1 && numel(entry)==8+entry(2) && entry(8)==(entry(2)>entry(6)),"Pallet cap");
                data(i,:) = entry(1:8);
            end
            cells(:,:,j,k) = data;
            if j<=numel(D.methods)
                entryIndex = entryIndex+1;
                trade(entryIndex,:) = [rate j k n mean(data(:,2:3),1) sum(data(:,8))];
            end
        end
    end
    for k = 1:numel(D.caps)
        b = cells(:,:,2,k);
        r = cells(:,:,5,k);
        u1 = cells(:,:,6,k);
        u2 = cells(:,:,7,k);
        cap = b(:,2);
        if D.caps(k)=="free"
            cap = b(:,5);
        end
        need(all(r(:,6)==cap & u1(:,6)==cap & u2(:,6)==cap & ...
            u1(:,2)<=cap & u2(:,2)<=cap & u1(:,8)==0 & u2(:,8)==0),"Pool limit");
        eligible = r(:,3);
        eligible(r(:,8)>0) = Inf;
        need(all(abs(u1(:,3)-min(b(:,3),eligible))<=1e-9),"Pool portfolio bound");
        allRules = cells(:,:,8,k);
        equalCount = cells(:,:,9,k);
        need(all(ismember(allRules(:,1),[1:9 14:17]) & ismember(equalCount(:,1),1:13)),"All-rule membership");
        for h = 8:9
            v = cells(:,:,h,k);
            need(all(v(:,5)==b(:,5) & v(:,6)==cap & v(:,2)<=cap & v(:,8)==0 & ...
                v(:,7)==(v(:,2)>v(:,5)) & v(:,4)==(v(:,1)==1)),"All-rule effective limit");
        end
        need(all(abs(allRules(:,3)-min(u1(:,3),u2(:,3)))<=1e-9),"All-rule union cost");
        main = rate==3 && D.caps(k)=="plus1";
        specs = [D.plan.primary.E2 D.plan.primary.E2Pool D.plan.descriptive.E2Bound];
        names = ["E2" "E2Pool" "E2Bound"];
        lhs = [r(:,3) u1(:,3) u1(:,3)];
        rhs = [b(:,3) u2(:,3) b(:,3)];
        for pos = 1:3
            level = D.plan.confidence;
            group = 3;
            if main
                level = specs(pos).confidence;
                group = 1+(pos==3);
            end
            entry = rap.pairedSummary(lhs(:,pos),rhs(:,pos),specs(pos).seed,level);
            if main
                summary.(names(pos)) = entry;
            end
            row = 28*(rateIndex-1)+7*(k-1)+pos;
            conditions(row,:) = [rate k pos group n entry.mean entry.better level entry.seed ...
                entry.percentile entry.bca entry.studentized];
        end
        more = ["E2AllRules" "E2AddB2" "E2VsB1" "E2Equal13"];
        others = [u2(:,3) u1(:,3) b(:,3) equalCount(:,3)];
        for pos = 1:4
            spec = D.plan.allRulesAmendment.contrasts.(more(pos));
            role = 2+(pos==4);
            entry = rap.pairedSummary(allRules(:,3),others(:,pos),spec.seed,spec.confidence);
            row = 28*(rateIndex-1)+7*(k-1)+3+pos;
            conditions(row,:) = [rate k 3+pos role n entry.mean entry.better spec.confidence spec.seed ...
                entry.percentile entry.bca entry.studentized];
        end
        if main
            need(all(b(:,5)==cells(:,2,1,k)+1),"Loose count");
            need(all(r(:,2)<=cap & r(:,8)==0),"Paired B1 count");
            ordered = sortrows([(1:n).' r(:,3) b(:,3) r(:,3)-b(:,3) r(:,2) b(:,2) ...
                u1(:,3) u2(:,3) u1(:,3)-u2(:,3) u1(:,2) u2(:,2) u1(:,3)-b(:,3)],[4 1]);
            points = [(1:n).' ordered];
        end
    end
end
samples = vertcat(pallets{:});
end

function [v,pairs] = supplyPanel(folder,D)
t = tagged(folder,"e3",D.mode);
pairs = D.pairs;
n = height(t)/(3*12);
need(n==fix(n) && n>0 && (D.mode~="pilot" || n==10),"Supply group count");
settings = [3:7 7*ones(1,7);4*ones(1,5) 0 8 16 4 4 4 4;6*ones(1,8) 2 3 4 6].';
v = zeros(size(settings,1)*numel(D.policies),10);
for j = 1:size(settings,1)
    r = t(number(t.design)==j,:);
    key = 3*(number(r.warehouse)-1)+number(r.arrivalDraw);
    need(all(number(r.seed)==2027470000+100*key),"Supply seed");
    need(all(number(r.arrivalDraw)>=1 & number(r.arrivalDraw)<=3) && ...
        isequal(sort(key),(1:3*n).'),"Matched arrival draws");
    need(all([number(r.robots) number(r.maxS) number(r.feedLimit)]==settings(j,:),'all'),"Design parameters");
    which = ["through" "stock"];
    mode = 1+(j==12);
    need(all(r.mode==which(mode)),"Supply mode");
    times = zeros(3*n,numel(D.policies));
    for k = 1:numel(D.policies)
        name = D.policies(k);
        need(all(r.(name+"_status")=="ok"),"Missing supply observation");
        times(key,k) = number(r.(name+"_sealS"));
        v((j-1)*numel(D.policies)+k,:) = [j settings(j,:) mode k height(r) n mean(times(:,k)) mean(times(:,k)-times(:,1))];
    end
    for key = ["E3" "E3Feed3"]
        spec = D.plan.primary.(key);
        if j~=spec.design
            continue
        end
        need(isequal(settings(j,:),[spec.robots spec.maxS spec.feedLimit]) && ...
            which(mode)==string(spec.mode),"Primary supply design");
        clusters = reshape(mean(reshape(times,3,n,[]),1),n,[]);
        pairs.(key) = rap.pairedSummary(clusters(:,3),clusters(:,1),spec.seed,spec.confidence);
        other = key+"Oneway";
        pairs.(other) = rap.pairedSummary(clusters(:,3),clusters(:,2), ...
            D.plan.secondary.(other).seed,D.plan.confidence);
    end
end
end

function [matrix,places] = stressPanels(folder,D)
t = tagged(folder,"e5",D.mode);
levels = rap.stressLevels();
matrix = zeros(numel(levels),13);
n = height(t)/numel(levels);
need(n>0 && n==fix(n) && (D.mode~="pilot" || n==10),"Stress design size");
for j = 1:numel(D.stress)
    for h = 0:3
        r = t(t.cause==D.stress(j) & number(t.level)==h,:);
        need(all(number(r.seed)==2027470000+100*(3*number(r.warehouse)-2)),"Stress seed");
        need(isequal(sort(number(r.warehouse)),(1:n).') && all(number(r.setting)==levels(j,h+1)) && ...
            all(r.status=="ok") && all(ismember(r.stalled,["True" "False"])),"Stress input");
        duration = mean(number(r.sealS));
        if h==0
            baseline = duration;
        end
        matrix((j-1)*size(levels,2)+h+1,:) = [j h levels(j,h+1) n duration duration-baseline mean(number(r.lateS)) ...
            sum(number(r.human)) mean(number(r.palletsMinusControl)) nnz(r.stalled=="True") ...
            sum(number(r.lost)) sum(number(r.duplicate)) sum(number(r.collisions))];
    end
end
t = tagged(folder,"e8",D.mode);
places = zeros(numel(D.locations),6);
need(height(t)==3*n*numel(D.locations),"Withdrawal roster");
for j = 1:numel(D.locations)
    r = t(t.location==D.locations(j),:);
    order = sortrows([number(r.warehouse) number(r.slot) number(r.carton)]);
    if j==1
        targets = order;
    end
    need(isequal(order(:,1:2),[repelem((1:n).',3) repmat((1:3).',n,1)]) && ...
        all(number(r.latencyS)==number(r.resolvedS)-number(r.requestS) & number(r.latencyS)>=0) && ...
        all(number(r.startS)<=number(r.requestS) & number(r.requestS)<number(r.endExclusiveS)),"Withdrawal window");
    need(isequal(order,targets) && height(r)==3*n && size(unique(order(:,1:2),'rows'),1)==3*n && ...
        all(r.status=="ok" & r.baselineStatus=="ok"),"Withdrawal pairing");
    places(j,:) = [j height(r) mean(number(r.latencyS)) mean(number(r.extraMoves)) ...
        mean(number(r.otherLateDeltaS)) mean(number(r.palletDelta))];
end
end

function v = discoveries(folder,panels)
t = dataFile(folder,"p5_weak_spots");
v = zeros(60*numel(panels),5);
for j = 1:numel(panels)
    a = t(t.source==panels(j) & t.pass=="before",:);
    need(isequal(number(a.attempt),(1:60).'),"E6 discovery budget");
    keys = strings(height(a),1);
    observed = 0;
    for i = 1:height(a)
        flag = number(a.admitted(i));
        level = -1;
        need(ismember(flag,[0 1]) && ismissing(a.level(i))==~flag,"Attempt status");
        if flag
            level = number(a.level(i));
            need(ismember(level,0:4),"Observation severity");
            if level>0
                need(~ismissing(a.signature(i)),"Missing cause");
                observed = observed+1;
                keys(observed) = a.signature(i);
            end
        end
        total = numel(unique(keys(1:observed)));
        need(number(a.distinct_so_far(i))==total,"Discovery curve");
        v((j-1)*height(a)+i,:) = [j i flag level total];
    end
end
end

function [v,names] = plantPanel(folder)
a = dataFile(folder,"p5_e7_timing");
t = a(a.milestone=="total",:);
close = dataFile(folder,"p5_e7_clearance");
metadata = jsondecode(fileread(fullfile(folder,'p5_e7.json'),Encoding="UTF-8"));
cases = metadata.cases;
names = string({cases.name});
need(numel(unique(names))==7 && height(t)==2*numel(names),"Timed histories");
v = zeros(height(t),8);
for i = 1:numel(cases)
    for slow = 0:1
        r = t(t.("case")==names(i) & number(t.slowed)==slow,:);
        gap = number(close.gap_mm(close.("case")==names(i) & number(close.slowed)==slow));
        variants = cases(i).variants;
        q = variants([variants.slow]==slow);
        need(cases(i).seed==20274800+i && height(r)==1 && isscalar(q) && ...
            numel(gap)==q.under100 && all(gap<100),"Clearance count");
        value = q.closest(4);
        need((isempty(gap) && value>=100) || (~isempty(gap) && abs(min(gap)-value)<=1e-9),"Clearance minimum");
        light = number(r.light_s);
        simulation = number(r.simulink_s);
        need(light==cases(i).lightS && abs(simulation-q.activeEndS)<1e-9 && ...
            abs(simulation/light-1-number(r.fraction_longer))<1e-9,"Timing record");
        v(2*i-1+slow,:) = [i slow light simulation 100*number(r.fraction_longer) value numel(gap) cases(i).seed];
    end
end
need(sum(v(:,7))==height(close),"Unmatched approach");
end

function v = decisions(folder)
v = zeros(5,7);
names = ["p2_recall_first" "p2_recall_runs" "p3_flow_runs" "p4_exceptions_runs" "p4_exceptions_repeat_runs"];
for j = 1:numel(names)
    r = dataFile(folder,names(j));
    n = height(r);
    low = 0;
    required = 0;
    if j<3
        mask = r.tier=="lower";
        required = nnz(mask);
        need(n==20 && required==7,"Gate two selection");
        low = nnz(mask & r.outcome=="done");
        count = nnz(r.outcome=="done");
        clean = ~any([number(r.collisions) number(r.unstable) number(r.mismatches)],'all');
        qualified = clean && low==required;
    elseif j==3
        count = 0;
        need(n==20,"Gate three selection");
        for i = 1:n
            flags = jsondecode(r.checks(i));
            need(numel(flags)==6 && islogical(flags),"Gate three checks");
            count = count+all(flags);
        end
        qualified = count==n;
    else
        need(n==50 && all(ismember(r.passed,["True" "False"])) && ...
            all((r.passed=="True")==ismissing(r.failedConditions)),"Gate four checks");
        count = nnz(r.passed=="True");
        qualified = count==n;
    end
    v(j,:) = [j n count n-count low required qualified];
end
end

function t = tagged(folder,series,mode)
t = dataFile(folder,"p5_"+series+"_"+mode);
need(all(t.label==mode),"Mixed labels");
if startsWith(series,["e1_" "e2_" "e4"])
    field = "tuningRank";
    required = 50;
    if mode=="formal"
        field = "orderRank";
        required = 500;
    end
    need(isequal(number(t.(field)),(1:required).'),"Pallet order roster");
end
end

function t = dataFile(folder,name)
file = fullfile(folder,name+".csv");
f = fopen(file,'rt');
assert(f>=0,'rap:FigureInput','Missing published file %s.',name);
guard = onCleanup(@()fclose(f));
names = split(string(fgetl(f)),",").';
clear guard
need(numel(names)==numel(unique(names)),"Repeated header");
opts = delimitedTextImportOptions('NumVariables',numel(names));
opts.VariableNamingRule = 'preserve';
opts.DataLines = [2 Inf];
opts.Delimiter = ',';
opts.VariableNames = names;
opts.VariableTypes = repmat("string",1,numel(names));
opts.ExtraColumnsRule = 'error';
opts.EmptyLineRule = 'error';
t = readtable(file,opts);
need(height(t)>0,"No observations");
end

function q = fieldsOf(raw)
q = number(split(raw,"/")).';
end

function z = number(x)
z = str2double(x);
need(all(isfinite(z),'all'),"Missing or nonfinite numeric field");
end

function need(valid,message)
if ~valid
    error('rap:FigureInput','%s',message);
end
end
