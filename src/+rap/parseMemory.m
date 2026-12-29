function info = parseMemory(meminfo, process, maximum, current, legacy)
%PARSEMEMORY Parse Linux text snapshots without reading the filesystem.
%   Inputs - Host, process and resource-limit text snapshots.
%   Outputs - Parsed usage and retained raw observations.
%   Units - bytes.
%   Errors - No named project error is declared here.
% Linux /proc labels its 1024-byte units "kB". cgroup files use bytes.
info.raw = struct('meminfo',string(meminfo),'status',string(process), ...
    'memoryMax',string(maximum),'memoryCurrent',string(current), ...
    'memoryLimitInBytes',string(legacy));
info.units = "bytes";
info.scope = "/proc/meminfo may describe the entire server, not an account quota. " + ...
    "VmRSS and VmHWM describe the process. The cgroup limit may be shared.";
info.memTotalBytes = kibibytes(meminfo,'MemTotal');
info.memAvailableBytes = kibibytes(meminfo,'MemAvailable');
info.swapTotalBytes = kibibytes(meminfo,'SwapTotal');
info.vmRSSBytes = kibibytes(process,'VmRSS');
info.vmHWMBytes = kibibytes(process,'VmHWM');
info.cgroupCurrentBytes = decimal(current);
info.sessionLimitBytes = decimal(maximum);
info.limitSource = "memory.max";
if strlength(strip(string(maximum))) == 0 && strlength(strip(string(current))) == 0
    info.sessionLimitBytes = decimal(legacy);
    info.limitSource = "memory.limit_in_bytes";
    % v1 represents an unbounded limit with a page-aligned LONG_MAX.
    if info.sessionLimitBytes >= 2^63 - 65536
        info.sessionLimitBytes = NaN;
    end
end
info.sessionLimitKnown = isfinite(info.sessionLimitBytes);
if ~info.sessionLimitKnown
    info.limitSource = "unknown";
end
info.hasHostFigures = isfinite(info.memTotalBytes) && isfinite(info.memAvailableBytes);
end

function value = kibibytes(text,key)
value = NaN;
match = regexp(char(text),['(?m)^' key ':[ \t]*(\d+)[ \t]+kB[ \t]*\r?$'],'tokens','once');
if ~isempty(match)
    value = 1024 * decimal(match{1});
    if ~isfinite(value)
        value = NaN;
    end
end
end

function value = decimal(text)
value = NaN;
token = strtrim(char(text));
if ~isempty(regexp(token,'^\d+$','once'))
    n = str2double(token);
    if isfinite(n)
        value = n;
    end
end
end
