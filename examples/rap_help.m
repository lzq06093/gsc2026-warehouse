function entry = rap_help(name)
%RAP_HELP Look up a local package contract without invoking the function.
%   rap_help("packOrder") prints the matching entry. Both "rap.packOrder"
%   and 'packOrder' are accepted. With one output, return the entry as text.
%   Inputs are case-sensitive. Paths and unlisted names raise demo:Help.
assert((ischar(name) && isrow(name)) || (isstring(name) && isscalar(name) && ...
    ~ismissing(name)),'demo:Help','Provide one package name.');
name = string(name);
assert(~isempty(regexp(char(name),'^(rap[.])?[A-Za-z][A-Za-z0-9_]*$','once')), ...
    'demo:Help','Use a function or class name.');
name = erase(name,"rap.");
root = fileparts(fileparts(mfilename('fullpath')));
pages = ["ab" "cd" "efgh" "ijklmnop" "qrs" "tuvwxyz"];
page = pages(contains(pages,lower(extractBefore(name,2))));
assert(isscalar(page),'demo:Help','Unknown name.');
source = fileread(fullfile(root,'docs','api',page+".md"),Encoding="UTF-8");
parts = split(replace(string(source),char(13),""),newline+"## rap.");
hit = parts(startsWith(parts,name+newline));
assert(isscalar(hit),'demo:Help','No unique reference entry for %s.',name);
entry = "rap."+strip(hit);
entry = erase(entry,["**" "`"]);
entry = replace(entry,newline+"- ",newline+"  ");
if nargout==0
    fprintf('%s\n',entry);
    clear entry
end
end
