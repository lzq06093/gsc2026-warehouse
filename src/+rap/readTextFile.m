function text = readTextFile(file)
%READTEXTFILE Read UTF-8 bytes without adding or removing line endings.
%   Inputs - Path to a text file.
%   Outputs - Decoded contents with original line endings.
%   Units - UTF-8 text.
%   Errors - Local identifiers include rap:MemoryRead.
[fid,msg] = fopen(file,'rb');
if fid < 0
    error('rap:MemoryRead','%s',msg);
end
closer = onCleanup(@() fclose(fid));
bytes = fread(fid,Inf,'*uint8');
[msg,err] = ferror(fid);
% Reading to EOF can leave the end-of-file indicator set.
if err ~= 0 && err ~= -4
    error('rap:MemoryRead','%s',msg);
end
if isempty(bytes)
    text = "";
else
    text = string(native2unicode(reshape(bytes,1,[]),'UTF-8'));
end
end
