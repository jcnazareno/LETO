function v = leto_field(s, name, default)
%LETO_FIELD Value of an optional struct field, or a default.
if isfield(s, name) && ~isempty(s.(name))
    v = s.(name);
else
    v = default;
end
end
