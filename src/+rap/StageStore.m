classdef StageStore
    %STAGESTORE Stage and computation scoped checkpoints for one writer.
    properties (SetAccess = private)
        Root
        Folder
        Stage
        ComputeVersion
        Code
        Release
        Platform
        FrameworkVersion
        Marker
        Log
        GlobalLog
    end

    methods
        function obj = StageStore(root, code, release, stage, platform, framework)
            if nargin < 4
                stage = rap.defaultStage();
            end
            if nargin < 5
                platform = computer;
            end
            if nargin < 6
                [~,~,framework] = rap.codeVersion();
            end
            obj.Platform = string(platform);
            obj.FrameworkVersion = string(framework);
            obj.Stage = stage;
            obj.ComputeVersion = stage.computeVersion;
            obj.Root = char(root);
            obj.Code = string(code);
            obj.Release = string(release);
            obj.Folder = fullfile(obj.Root,'out',char(stage.name),char(obj.ComputeVersion));
            obj.Marker = fullfile(obj.Folder,'active.mat');
            obj.Log = fullfile(obj.Folder,'session_log.csv');
            obj.GlobalLog = fullfile(obj.Root,'out','session_log.csv');
            if ~isfolder(obj.Folder)
                mkdir(obj.Folder);
            end
        end

        function cleanup(obj)
            % Never sweep MATLAB's generic temporary files or previous runs.
            prefix = ['rap' char(obj.Stage.name) 'tmp_'];
            for folder = {obj.Folder,fileparts(obj.GlobalLog),obj.Root}
                items = dir(fullfile(folder{1},[prefix '*']));
                for k = 1:numel(items)
                    name = items(k).name;
                    if ~items(k).isdir && ~isempty(regexp(name, ...
                            ['^' prefix '[A-Za-z0-9_-]+\.(mat|txt|zip|png)$'],'once'))
                        delete(fullfile(folder{1},name));
                    end
                end
            end
        end

        function [record, reusable] = read(obj, name)
            % Preserve ordinary failures for diagnostics, but always retry them.
            record = [];
            reusable = false;
            file = fullfile(obj.Folder,char(name + ".mat"));
            if ~isfile(file)
                return
            end
            try
                s = load(file,'record');
                x = s.record;
                fields = {'name','stage','computeVersion','codeVersion','matlabVersion','status','diagnostic', ...
                    'platform','frameworkVersion','details','checkedJST','seconds','attemptId','interruptions','halted'};
                if ~isstruct(x) || ~isscalar(x) || ~all(isfield(x,fields))
                    return
                end
                for field = ["name" "stage" "computeVersion" "codeVersion" "matlabVersion" "status" ...
                        "diagnostic" "checkedJST" "attemptId" "platform" "frameworkVersion"]
                    v = x.(field);
                    if ~isstring(v) || ~isscalar(v) || ismissing(v)
                        return
                    end
                end
                if x.name ~= name || x.stage ~= obj.Stage.name || x.computeVersion ~= obj.ComputeVersion || ...
                        x.matlabVersion ~= obj.Release || x.platform ~= obj.Platform || ...
                        strlength(x.frameworkVersion) == 0 || strlength(x.codeVersion) == 0 || ...
                        strlength(x.attemptId) == 0 || strlength(x.checkedJST) == 0 || ...
                        ~isstruct(x.details) || ~isscalar(x.details) || ...
                        ~ismember(x.status,["passed" "failed" "unavailable"]) || ...
                        (x.status == "unavailable" && rap.stageFailure(name,obj.Stage) ~= "unavailable") || ...
                        ~islogical(x.halted) || ~isscalar(x.halted)
                    return
                end
                validateattributes(x.seconds,{'double'},{'scalar','real','finite','nonnegative'});
                validateattributes(x.interruptions,{'double'},{'scalar','integer','nonnegative','finite'});
                if x.halted && (x.status ~= "failed" || x.interruptions < 2)
                    return
                end
                if name == "image" && x.status == "passed" && ...
                        ~isfile(fullfile(obj.Folder,'probe.png'))
                    return
                end
                record = x;
                reusable = x.status == "passed" || x.status == "unavailable" || x.halted;
            catch
                % Truncated or incompatible files must not be reused.
                record = [];
                reusable = false;
            end
        end

        function [records, reusable] = loadAll(obj, jobs)
            records = cell(size(jobs));
            reusable = false(size(jobs));
            for k = 1:numel(jobs)
                [records{k},reusable(k)] = obj.read(jobs(k));
            end
        end

        function done = isComplete(obj)
            % Ignore stale summaries after a retry or a failed export.
            done = false;
            file = fullfile(obj.Folder,'summary.json');
            if isfile(obj.Marker) || ~isfile(file)
                return
            end
            try
                s = jsondecode(fileread(file));
                if string(s.stage) ~= obj.Stage.name || string(s.status) ~= "COMPLETE" || ...
                        string(s.computeVersion) ~= obj.ComputeVersion || ...
                        string(s.matlabVersion) ~= obj.Release || string(s.platform) ~= obj.Platform || ...
                        ~isfile(fullfile(obj.Root,s.resultZip))
                    return
                end
                [records,reuse] = obj.loadAll(obj.Stage.jobs);
                if ~all(reuse) || numel(records) ~= numel(s.probes) || ...
                        rap.stageSummary(records,obj.Stage) ~= "COMPLETE"
                    return
                end
                for k = 1:numel(records)
                    if iscell(s.probes)
                        saved = s.probes{k};
                    else
                        saved = s.probes(k);
                    end
                    if string(saved.attemptId) ~= records{k}.attemptId || ...
                            string(saved.status) ~= records{k}.status
                        return
                    end
                end
                done = true;
            catch
                % An unreadable or incomplete summary cannot advance the pipeline.
                done = false;
            end
        end

        function m = beginProbe(obj, name, started, interruptions)
            if isfile(obj.Marker)
                error('rap:ActiveProbe','Resolve the pending probe before starting another.');
            end
            [~,token] = fileparts(tempname(obj.Folder));
            m = struct('name',name,'started',started,'stage',obj.Stage.name, ...
                'computeVersion',obj.ComputeVersion,'codeVersion',obj.Code, ...
                'matlabVersion',obj.Release,'platform',obj.Platform, ...
                'frameworkVersion',obj.FrameworkVersion,'interruptions',interruptions, ...
                'attemptId',string(token));
            obj.saveMat(obj.Marker, m);
        end

        function x = finish(obj, m, result)
            % The marker is removed only after its matching MAT file is durable.
            x = result;
            x.name = m.name;
            x.stage = m.stage;
            x.computeVersion = m.computeVersion;
            x.codeVersion = m.codeVersion;
            x.matlabVersion = m.matlabVersion;
            x.platform = m.platform;
            x.frameworkVersion = m.frameworkVersion;
            x.checkedJST = string(rap.StageStore.stamp(rap.StageStore.nowJST()));
            x.attemptId = m.attemptId;
            if ~isfield(x,'interruptions')
                x.interruptions = m.interruptions;
            end
            if ~isfield(x,'halted')
                x.halted = false;
            end
            obj.saveMat(fullfile(obj.Folder,char(m.name + ".mat")),x);
            delete(obj.Marker);
        end

        function recover(obj, nowTime)
            if ~isfile(obj.Marker)
                return
            end
            s = load(obj.Marker,'record');
            m = s.record;
            fields = {'name','stage','computeVersion','codeVersion','matlabVersion', ...
                'platform','frameworkVersion','attemptId','started','interruptions'};
            if ~isstruct(m) || ~isscalar(m) || ~all(isfield(m,fields)) || ...
                    ~isstring(m.name) || ~isscalar(m.name) || ~ismember(m.name,obj.Stage.jobs) || ...
                    m.stage ~= obj.Stage.name || m.computeVersion ~= obj.ComputeVersion || ...
                    ~isstring(m.platform) || ~isscalar(m.platform) || ismissing(m.platform) || ...
                    strlength(m.platform) == 0 || ...
                    ~isstring(m.frameworkVersion) || ~isscalar(m.frameworkVersion) || ...
                    ismissing(m.frameworkVersion) || strlength(m.frameworkVersion) == 0 || ...
                    ~isdatetime(m.started) || isnat(m.started)
                error('rap:BadMarker','Unrecognized %s marker. Preserve it for review.',obj.Stage.name);
            end
            [x,reuse] = obj.read(m.name);
            if ~isempty(x) && (reuse || x.attemptId == m.attemptId)
                delete(obj.Marker);
                return
            end
            % Freeze the charge before touching either CSV. A second interruption
            % during recovery can replay the same row without charging it twice.
            if ~isfield(m,'charge')
                m.charge = min(900,max(0,seconds(nowTime-m.started)));
                obj.saveMat(obj.Marker,m);
            end
            obj.logSession(m.started,[],1,0,1,"INTERRUPTED",m.charge,m.matlabVersion,m.codeVersion);
            if m.matlabVersion ~= obj.Release || m.platform ~= obj.Platform
                % Charge the old attempt but do not reuse it on a new release or platform.
                delete(obj.Marker);
                return
            end
            count = m.interruptions + 1;
            status = rap.stageFailure(m.name,obj.Stage);
            halted = status == "failed" && count >= 2;
            message = "Previous execution did not return.";
            if halted
                message = "Stopped due to interruption. Two attempts did not return.";
            end
            result = struct('status',status,'diagnostic',message, ...
                'details',struct('interrupted',true),'seconds',m.charge, ...
                'interruptions',count,'halted',halted);
            obj.finish(m,result);
        end

        function logSession(obj, startTime, endTime, attempts, reused, remaining, status, duration, release, code)
            if nargin < 10
                code = obj.Code;
            end
            startLabel = rap.StageStore.stamp(startTime);
            endLabel = '';
            if ~isempty(endTime)
                endLabel = rap.StageStore.stamp(endTime);
            end
            header = 'start_jst,end_jst,stage,attempted,reused,remaining,matlab_version,code_version,compute_version,status,seconds';
            row = sprintf('%s,%s,%s,%d,%d,%d,"%s",%s,%s,%s,%.3f',startLabel,endLabel, ...
                obj.Stage.name,attempts,reused,remaining,strrep(char(release),'"','""'), ...
                code,obj.ComputeVersion,status,duration);
            for path = {obj.Log,obj.GlobalLog}
                file = path{1};
                previous = [header newline];
                if isfile(file)
                    previous = fileread(file);
                    if ~startsWith(previous,header)
                        error('rap:LogSchema','Keep the old log and use a fresh project folder.');
                    end
                    if status == "INTERRUPTED" && any(splitlines(string(previous)) == string(row))
                        continue
                    end
                    if ~endsWith(previous,newline)
                        previous = [previous newline]; %#ok<AGROW>
                    end
                end
                rap.StageStore.writeText(file,[previous row newline],obj.Stage.name);
            end
        end

        function [total, warnings] = previousSeconds(obj)
            total = 0;
            warnings = "";
            if ~isfile(obj.Log)
                return
            end
            lines = splitlines(string(fileread(obj.Log)));
            stampPattern = '\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} JST';
            pattern = ['^' stampPattern ',(' stampPattern ')?,' char(obj.Stage.name) ',\d+,\d+,\d+,' ...
                '"[^"]+",[^,]+,' char(obj.ComputeVersion) ',(COMPLETE|CONTINUE|ERROR|INTERRUPTED),(\d+(?:\.\d+)?)$'];
            for k = 1:numel(lines)
                line = strtrim(lines(k));
                if strlength(line) == 0 || (k == 1 && startsWith(line,"start_jst,"))
                    continue
                end
                parts = split(line,',');
                duration = str2double(parts(end));
                if isempty(regexp(char(line),pattern,'once')) || ~isfinite(duration) || ...
                        (parts(2) == "") ~= (parts(end-1) == "INTERRUPTED")
                    warnings = warnings + "Invalid session_log.csv row " + string(k) + ...
                        " ignored. Its duration is unknown." + newline;
                    continue
                end
                total = total + duration;
            end
        end
    end

    methods (Static)
        function t = nowJST()
            t = datetime('now','TimeZone','Asia/Tokyo');
        end

        function text = stamp(t)
            t.TimeZone = 'Asia/Tokyo';
            t.Format = 'yyyy-MM-dd HH:mm:ss.SSS';
            text = [char(t) ' JST'];
        end

        function tmp = temporary(folder, extension, stageName)
            if nargin < 3
                first = rap.defaultStage();
                stageName = first.name;
            end
            [~,token] = fileparts(tempname(folder));
            tmp = fullfile(folder,['rap' char(stageName) 'tmp_' token extension]);
        end

        function writeText(file, content, stageName)
            if nargin < 3
                first = rap.defaultStage();
                stageName = first.name;
            end
            tmp = rap.StageStore.temporary(fileparts(file),'.txt',stageName);
            [fid,msg] = fopen(tmp,'w','n','UTF-8');
            if fid < 0
                error('rap:WriteFailed','%s',msg);
            end
            closer = onCleanup(@() fclose(fid));
            count = fprintf(fid,'%s',char(content));
            if count < 0
                error('rap:WriteFailed','Cannot write %s.',file);
            end
            clear closer
            movefile(tmp,file,'f');
        end
    end

    methods (Access = private)
        function saveMat(obj, file, record)
            tmp = rap.StageStore.temporary(obj.Folder,'.mat',obj.Stage.name);
            save(tmp,'record','-v7');
            movefile(tmp,file,'f');
        end
    end
end
