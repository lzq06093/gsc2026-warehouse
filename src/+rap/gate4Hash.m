function h = gate4Hash(text)
%GATE4HASH SHA-256 of UTF-8 text, using the standard bundled digest provider.
engine = java.security.MessageDigest.getInstance('SHA-256');
bytes = unicode2native(char(text),'UTF-8');
raw = typecast(engine.digest(typecast(bytes,'int8')),'uint8');
h = string(lower(reshape(dec2hex(raw,2).',1,[])));
end
