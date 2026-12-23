classdef S1Store
    %S1STORE Versioned T1 checkpoints for one writer in MATLAB Online.
    properties (SetAccess = private)
        Root
        Folder
        Code
        Release
        Marker
        Log
        GlobalLog
    end

    methods
        function obj = S1Store(root, code, release)
            obj.Root = char(root);
            obj.Code = string(code);
            obj.Release = string(release);
            obj.Folder = fullfile(obj.Root,'out','S1',char(code));
            obj.Marker = fullfile(obj.Folder,'active.mat');
            obj.Log = fullfile(obj.Folder,'session_log.csv');
            obj.GlobalLog = fullfile(obj.Root,'out','session_log.csv');
            if ~isfolder(obj.Folder)
                mkdir(obj.Folder);
            end
        end

        function cleanup(obj)
            % Never sweep MATLAB's generic temporary files or previous runs.
            for folder = {obj.Folder,fileparts(obj.GlobalLog),obj.Root}
                items = dir(fullfile(folder{1},'rapS1tmp_*'));
                for k = 1:numel(items)
                    name = items(k).name;
                    if ~items(k).isdir && ~isempty(regexp(name, ...
                            '^rapS1tmp_[A-Za-z0-9_-]+\.(mat|txt|zip|png)$','once'))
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
                fields = {'name','codeVersion','matlabVersion','status','diagnostic', ...
                    'details','checkedJST','seconds','attemptId','interruptions','halted'};
                if ~isstruct(x) || ~isscalar(x) || ~all(isfield(x,fields))
                    return
                end
                for field = ["name" "codeVersion" "matlabVersion" "status" ...
                        "diagnostic" "checkedJST" "attemptId"]
                    v = x.(field);
                    if ~isstring(v) || ~isscalar(v) || ismissing(v)
                        return
                    end
                end
                if x.name ~= name || x.codeVersion ~= obj.Code || x.matlabVersion ~= obj.Release || ...
                        strlength(x.attemptId) == 0 || strlength(x.checkedJST) == 0 || ...
                        ~isstruct(x.details) || ~isscalar(x.details) || ...
                        ~ismember(x.status,["passed" "failed" "unavailable"]) || ...
                        (x.status == "unavailable" && rap.s1Failure(name) ~= "unavailable") || ...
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

        function m = beginProbe(obj, name, started, interruptions)
            if isfile(obj.Marker)
                error('rap:ActiveProbe','Resolve the pending probe before starting another.');
            end
            [~,token] = fileparts(tempname(obj.Folder));
            m = struct('name',name,'started',started,'codeVersion',obj.Code, ...
                'matlabVersion',obj.Release,'interruptions',interruptions, ...
                'attemptId',string(token));
            obj.saveMat(obj.Marker, m);
        end

        function x = finish(obj, m, result)
            % The marker is removed only after its matching MAT file is durable.
            x = result;
            x.name = m.name;
            x.codeVersion = m.codeVersion;
            x.matlabVersion = m.matlabVersion;
            x.checkedJST = string(rap.S1Store.stamp(rap.S1Store.nowJST()));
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
            c = rap.config();
            if ~isstring(m.name) || ~isscalar(m.name) || ~ismember(m.name,c.s1Jobs) || ...
                    m.codeVersion ~= obj.Code || ~isdatetime(m.started) || isnat(m.started)
                error('rap:BadMarker','Unrecognized S1 marker. Preserve it for review.');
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
            obj.logSession(m.started,[],1,0,1,"INTERRUPTED",m.charge,m.matlabVersion);
            if m.matlabVersion ~= obj.Release
                % Charge the old attempt but do not reuse it on a new release.
                delete(obj.Marker);
                return
            end
            count = m.interruptions + 1;
            status = rap.s1Failure(m.name);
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

        function logSession(obj, startTime, endTime, attempts, reused, remaining, status, duration, release)
            startLabel = rap.S1Store.stamp(startTime);
            endLabel = '';
            if ~isempty(endTime)
                endLabel = rap.S1Store.stamp(endTime);
            end
            header = 'start_jst,end_jst,stage,attempted,reused,remaining,matlab_version,code_version,status,seconds';
            row = sprintf('%s,%s,S1,%d,%d,%d,"%s",%s,%s,%.3f',startLabel,endLabel, ...
                attempts,reused,remaining,strrep(char(release),'"','""'),obj.Code,status,duration);
            for path = {obj.Log,obj.GlobalLog}
                file = path{1};
                previous = [header newline];
                if isfile(file)
                    previous = fileread(file);
                    if status == "INTERRUPTED" && any(splitlines(string(previous)) == string(row))
                        continue
                    end
                    if ~endsWith(previous,newline)
                        previous = [previous newline]; %#ok<AGROW>
                    end
                end
                rap.S1Store.writeText(file,[previous row newline]);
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
            pattern = ['^' stampPattern ',(' stampPattern ')?,S1,\d+,\d+,\d+,' ...
                '"[^"]+",' char(obj.Code) ',(COMPLETE|CONTINUE|ERROR|INTERRUPTED),(\d+(?:\.\d+)?)$'];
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

        function tmp = temporary(folder, extension)
            [~,token] = fileparts(tempname(folder));
            tmp = fullfile(folder,['rapS1tmp_' token extension]);
        end

        function writeText(file, content)
            tmp = rap.S1Store.temporary(fileparts(file),'.txt');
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
            tmp = rap.S1Store.temporary(obj.Folder,'.mat');
            save(tmp,'record','-v7');
            movefile(tmp,file,'f');
        end
    end
end
