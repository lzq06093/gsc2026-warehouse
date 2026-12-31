function writeFigureData(D,folder)
%WRITEFIGUREDATA Export the plotted observations, all contrasts and their coverage.
%   Inputs - Plot source data and fresh output directory.
%   Outputs - No value. Writes displayed observations and paired estimates.
%   Units - per-series units.
%   Errors - Local identifiers include rap:FigureOutput.
head = [ ...
    "unit,role,x_cell,y_cell,heavy,dy" ...
    "box,p_request,moves_alone,erc_contribution,pair_contribution" ...
    "rate_pct,order_rank_or_zero,pallet_or_bin,formula_moves,sample_moves,pair_moves,pair_excess,members,orders" ...
    "rate_pct,method,budget,n,mean_pallets,mean_erc,over_effective" ...
    "position,order,m1r_erc,b1_erc,delta_moves,m1r_pallets,b1_pallets,m1rb_erc,b1b2_erc,pool_delta_moves,m1rb_pallets,b1b2_pallets,bound_delta_moves" ...
    "design,robots,max_delay_s,feed_slots,mode,method,n_runs,n_warehouses,mean_seal_s,vs_fixed_s" ...
    "tier,policy,slots,available,manual,matched,mean_moves,mean_seconds,total_recorded_moves,total_recorded_seconds,local_pairs,local_handoffs,local_minus_policy_s,policy_stops,local_stops" ...
    "factor,level,setting,groups,mean_seal_s,mean_change_s,mean_late_s,human_calls,mean_extra_pallets,stalls,lost,duplicates,collisions" ...
    "location,n,mean_latency_s,mean_extra_moves,mean_other_late_s,mean_pallet_delta" ...
    "source,attempt,admitted,level,distinct" ...
    "case,slowed,light_s,simulink_s,change_pct,min_gap_mm,close_samples,seed" ...
    "assessment,runs,passed,failed,lower_pass,lower_n,qualified"];
for i = 1:numel(D.F)
    emit(fullfile(folder,D.names(i)+".csv"),head(i),D.F{i},D.keys{i});
end
names = ["E2" "E2Pool" "E2Bound" "E3" "E3Feed3" "E3Oneway" "E3Feed3Oneway" D.e4.ids];
groups = ["primary" "secondary" "reference" "descriptive"];
matched = zeros(numel(names),29);
for i = 1:numel(names)
    q = D.pairs.(names(i));
    role = find(arrayfun(@(g) isfield(D.plan.(g),names(i)),groups));
    spec = D.plan.(groups(role)).(names(i));
    confidence = D.plan.confidence;
    if isfield(spec,'confidence')
        confidence = spec.confidence;
    end
    design = 0;
    slots = 0;
    availability = [q.n 0 0 1 1];
    if startsWith(names(i),"E3")
        design = spec.design;
        slots = spec.feedLimit;
    elseif startsWith(names(i),"E4")
        row = D.e4.summary(find(names(i)==D.e4.ids,1),:);
        assert(row(6)==q.n,'rap:FigureOutput','Wrong pair count.');
        availability = row([5 7:10]);
    end
    matched(i,:) = [i q.n q.seed q.draws q.mean q.median q.better q.worse q.tied q.worst q.constant ...
        q.usable q.bias q.acceleration q.percentile q.bca q.studentized role confidence design slots availability];
end
columns = "id,n,seed,draws,mean,median,better,worse,tied,worst,constant,usable,bias,acceleration,"+ ...
    "percentileLo,percentileHi,bcaLo,bcaHi,studentizedLo,studentizedHi,"+ ...
    "scope,confidence,design,feed_slots,available,first_handoffs,second_handoffs,first_stops,second_stops";
emit(fullfile(folder,'paired.csv'),columns,matched,{1,names;21,groups;28,D.e4.labels;29,D.e4.labels});
columns = "condition,scope,comparator,unit,available,paired,local_handoffs,other_handoffs,"+ ...
    "local_stops,other_stops,mean,median,lower,tied,higher";
emit(fullfile(folder,'e4_comparisons.csv'),columns,D.e4.summary, ...
    {1,D.e4.conditions;2,["primary" "reference" "exploratory"];3,D.e4.comparators; ...
    4,["seconds" "moves"];9,D.e4.labels;10,D.e4.labels});
columns = "rate_pct,budget,id,scope,n,mean,better,confidence,seed,"+ ...
    "percentileLo,percentileHi,bcaLo,bcaHi,studentizedLo,studentizedHi";
emit(fullfile(folder,'e2_conditions.csv'),columns,D.conditions, ...
    {2,D.caps;3,["E2" "E2Pool" "E2Bound" "E2AllRules" "E2AddB2" "E2VsB1" "E2Equal13"]; ...
    4,["primary" "descriptive" "exploratory"]});
end

function emit(file,header,matrix,keys)
assert(~isfile(file) && all(isfinite(matrix),'all') && count(header,",")+1==size(matrix,2), ...
    'rap:FigureOutput','Existing output or invalid table.');
v = compose("%.17g",matrix(:));
v = reshape(v,size(matrix));
for j = 1:size(keys,1)
    column = keys{j,1};
    names = keys{j,2};
    v(:,column) = reshape(names(matrix(:,column)),[],1);
end
f = fopen(file,'wb');
assert(f>=0);
guard = onCleanup(@()fclose(f));
fprintf(f,'%s\n',header);
fprintf(f,'%s\n',join(v,",",2));
end
