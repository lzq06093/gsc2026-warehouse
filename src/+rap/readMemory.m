function info = readMemory(reader)
%READMEMORY Use Windows counters by default on Windows. Injected readers
% always exercise the same text path, regardless of the host platform.
%   Inputs - Optional text reader callback.
%   Outputs - Available memory observations, scope and diagnostics.
%   Units - bytes.
%   Errors - No named project error is declared here.
if nargin == 0 && ispc
    info = struct('source',"MATLAB memory on Windows",'units',"bytes", ...
        'scope',"Host and MATLAB process snapshot. No account quota inferred.", ...
        'memTotalBytes',NaN,'memAvailableBytes',NaN,'sessionLimitKnown',false, ...
        'sessionLimitBytes',NaN,'hasHostFigures',false,'readDiagnostics',struct());
    try
        [user,host] = memory();
        total = host.PhysicalMemory.Total;
        available = host.PhysicalMemory.Available;
        info.matlabReservedBytes = user.MemUsedMATLAB;
        info.availableArrayBytes = user.MemAvailableAllArrays;
        info.hasHostFigures = isfinite(total) && total > 0 && ...
            isfinite(available) && available >= 0 && available <= total;
        info.memTotalBytes = total;
        info.memAvailableBytes = available;
    catch ex
        info.readDiagnostics.memory = string(ex.message);
    end
    return
end
if nargin == 0
    reader = @rap.readTextFile;
end
names = ["meminfo" "status" "memoryMax" "memoryCurrent" "memoryLimitInBytes"];
files = ["/proc/meminfo" "/proc/self/status" "/sys/fs/cgroup/memory.max" ...
    "/sys/fs/cgroup/memory.current" "/sys/fs/cgroup/memory/memory.limit_in_bytes"];
raw = strings(size(files));
diagnostics = struct();
for k = 1:numel(files)
    if k == 5 && (strlength(strip(raw(3))) > 0 || strlength(strip(raw(4))) > 0)
        break
    end
    try
        raw(k) = reader(files(k));
        if strlength(strip(raw(k))) == 0
            diagnostics.(names(k)) = "Empty file.";
        end
    catch ex
        diagnostics.(names(k)) = string(ex.message);
    end
end
info = rap.parseMemory(raw(1),raw(2),raw(3),raw(4),raw(5));
info.sources = files;
info.readDiagnostics = diagnostics;
end
