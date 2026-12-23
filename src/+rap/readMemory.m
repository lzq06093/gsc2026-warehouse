function info = readMemory(reader)
%READMEMORY Read only the fixed memory sources. Failures are independent.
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
